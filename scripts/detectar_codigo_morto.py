#!/usr/bin/env python3
"""Lista funções e métodos definidos sem referência aparente no repositório.

Heurística estática: não substitui revisão humana. Falsos positivos comuns
estão documentados na skill dead-code-audit.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Set, Tuple

SKIP_DIR_NAMES = {
    ".git",
    ".venv",
    ".venv-ci",
    "venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    "dist",
    "build",
    ".tmp",
    "htmlcov",
    "site-packages",
}

PY_ENTRY_PREFIXES = ("test_",)
PY_ENTRY_NAMES = {
    "main",
    "setUp",
    "tearDown",
    "setUpClass",
    "tearDownClass",
    "pytest_configure",
    "pytest_collection_modifyitems",
}

JS_DEF_PATTERNS = [
    re.compile(r"\bfunction\s+([A-Za-z_$][\w$]*)\s*\("),
    re.compile(r"\b(?:async\s+)?function\s*\*\s*([A-Za-z_$][\w$]*)\s*\("),
    re.compile(
        r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:function\b|\()"
    ),
    re.compile(r"\b([A-Za-z_$][\w$]*)\s*:\s*(?:async\s*)?function\b"),
    re.compile(
        r"^\s*(?:async\s+)?([A-Za-z_$][\w$]*)\s*\([^;]*\)\s*\{",
        re.MULTILINE,
    ),
]

JS_SKIP_METHOD_NAMES = {
    "if",
    "for",
    "while",
    "switch",
    "catch",
    "function",
    "return",
    "with",
}


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def iter_files(root: Path, suffixes: Tuple[str, ...]) -> Iterable[Path]:
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(
            part in SKIP_DIR_NAMES or part.startswith(".venv") for part in path.parts
        ):
            continue
        if path.suffix.lower() in suffixes:
            yield path


def _decorator_names(node: ast.AST) -> List[str]:
    names: List[str] = []
    for dec in getattr(node, "decorator_list", []) or []:
        cur = dec
        if isinstance(cur, ast.Call):
            cur = cur.func
        if isinstance(cur, ast.Name):
            names.append(cur.id)
        elif isinstance(cur, ast.Attribute):
            names.append(cur.attr)
    return names


def _is_py_entry(name: str, decorators: List[str]) -> bool:
    if name.startswith("__") and name.endswith("__"):
        return True
    if name in PY_ENTRY_NAMES or name.startswith(PY_ENTRY_PREFIXES):
        return True
    entry_decs = {
        "router",
        "get",
        "post",
        "put",
        "patch",
        "delete",
        "websocket",
        "fixture",
        "validator",
        "field_validator",
        "model_validator",
        "classmethod",
        "staticmethod",
        "property",
        "abstractmethod",
        "override",
        "app",
        "celery",
        "task",
        "event",
        "on_event",
        "middleware",
        "exception_handler",
    }
    return any(d in entry_decs or d.endswith("router") for d in decorators)


class _PyCollector(ast.NodeVisitor):
    def __init__(self, path: Path) -> None:
        self.path = path
        self.defs: List[Dict[str, object]] = []
        self.uses: Set[str] = set()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._add_def(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._add_def(node)
        self.generic_visit(node)

    def visit_Name(self, node: ast.Name) -> None:
        if isinstance(node.ctx, ast.Load):
            self.uses.add(node.id)
        self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> None:
        self.uses.add(node.attr)
        self.generic_visit(node)

    def visit_Constant(self, node: ast.Constant) -> None:
        if isinstance(node.value, str) and node.value.isidentifier():
            self.uses.add(node.value)
        self.generic_visit(node)

    def _add_def(self, node: ast.AST) -> None:
        name = getattr(node, "name", "")
        decorators = _decorator_names(node)
        self.defs.append(
            {
                "name": name,
                "lineno": getattr(node, "lineno", 0),
                "entry": _is_py_entry(name, decorators),
                "kind": "async" if isinstance(node, ast.AsyncFunctionDef) else "def",
            }
        )


def scan_python(root: Path) -> Tuple[List[Dict[str, object]], Set[str]]:
    defs: List[Dict[str, object]] = []
    uses: Set[str] = set()
    backend = root / "backend"
    scan_roots = [backend] if backend.is_dir() else [root]
    extra = [root / "scripts", root / "backend" / "scripts"]
    files: List[Path] = []
    for base in scan_roots + extra:
        if base.is_dir():
            files.extend(iter_files(base, (".py",)))
    seen: Set[Path] = set()
    for path in files:
        if path in seen:
            continue
        seen.add(path)
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (OSError, SyntaxError):
            continue
        collector = _PyCollector(path)
        collector.visit(tree)
        rel = str(path.relative_to(root))
        for item in collector.defs:
            defs.append({**item, "file": rel, "lang": "python"})
        uses |= collector.uses
    return defs, uses


def _js_defined_names(text: str) -> List[Tuple[str, int]]:
    found: List[Tuple[str, int]] = []
    for pattern in JS_DEF_PATTERNS:
        for match in pattern.finditer(text):
            name = match.group(1)
            if name in JS_SKIP_METHOD_NAMES:
                continue
            lineno = text.count("\n", 0, match.start()) + 1
            found.append((name, lineno))
    # unique by name+line
    uniq: Dict[Tuple[str, int], None] = {}
    for item in found:
        uniq[item] = None
    return list(uniq.keys())


def scan_javascript(root: Path) -> Tuple[List[Dict[str, object]], str]:
    frontend = root / "frontend"
    blobs: List[str] = []
    defs: List[Dict[str, object]] = []
    bases = [frontend] if frontend.is_dir() else [root]
    for base in bases:
        for path in iter_files(base, (".js", ".html")):
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            blobs.append(text)
            rel = str(path.relative_to(root))
            for name, lineno in _js_defined_names(text):
                defs.append(
                    {
                        "name": name,
                        "lineno": lineno,
                        "entry": name.startswith("test") or name in {"main"},
                        "kind": "function",
                        "file": rel,
                        "lang": "javascript",
                    }
                )
    return defs, "\n".join(blobs)


def js_is_used(name: str, corpus: str, def_count: int) -> bool:
    # Count identifier occurrences; definition itself counts as one or more.
    pattern = re.compile(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])")
    hits = len(pattern.findall(corpus))
    return hits > def_count


def collect_unused(
    defs: List[Dict[str, object]],
    py_uses: Set[str],
    js_corpus: str,
) -> List[Dict[str, object]]:
    js_def_counts: Dict[str, int] = defaultdict(int)
    for item in defs:
        if item["lang"] == "javascript":
            js_def_counts[str(item["name"])] += 1

    unused: List[Dict[str, object]] = []
    for item in defs:
        if item.get("entry"):
            continue
        name = str(item["name"])
        if item["lang"] == "python":
            if name not in py_uses:
                unused.append(item)
        else:
            if not js_is_used(name, js_corpus, js_def_counts[name]):
                unused.append(item)
    unused.sort(key=lambda r: (str(r["lang"]), str(r["file"]), int(r["lineno"])))
    return unused


def filter_prefix(
    rows: List[Dict[str, object]], prefix: str | None
) -> List[Dict[str, object]]:
    if not prefix:
        return rows
    return [r for r in rows if str(r["file"]).startswith(prefix)]


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Detecta funções/métodos definidos sem uso aparente."
    )
    parser.add_argument(
        "--prefix",
        help="Limita o relatório a ficheiros com este prefixo (ex.: backend/app/games/tormenta)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Saída JSON em vez de texto.",
    )
    parser.add_argument(
        "--lang",
        choices=("python", "javascript", "all"),
        default="all",
    )
    args = parser.parse_args(argv)

    root = repo_root()
    py_defs: List[Dict[str, object]] = []
    py_uses: Set[str] = set()
    js_defs: List[Dict[str, object]] = []
    js_corpus = ""
    if args.lang in ("python", "all"):
        py_defs, py_uses = scan_python(root)
    if args.lang in ("javascript", "all"):
        js_defs, js_corpus = scan_javascript(root)
    defs = py_defs + js_defs
    unused = collect_unused(defs, py_uses, js_corpus)
    if args.lang != "all":
        unused = [r for r in unused if r["lang"] == args.lang]
        defs = [r for r in defs if r["lang"] == args.lang]
    unused = filter_prefix(unused, args.prefix)
    defs = filter_prefix(defs, args.prefix)

    payload = {
        "defined": len(defs),
        "unused_candidates": len(unused),
        "items": unused,
    }
    if args.json:
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0

    print(f"Definidos: {payload['defined']}")
    print(f"Candidatos sem uso: {payload['unused_candidates']}")
    current_file = None
    for item in unused:
        path = str(item["file"])
        if path != current_file:
            current_file = path
            print(f"\n{path}")
        print(f"  L{item['lineno']}: {item['name']} ({item['lang']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

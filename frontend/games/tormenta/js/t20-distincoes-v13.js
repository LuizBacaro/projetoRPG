/**
 * HA-5 — distinção na ficha (Heróis de Arton).
 */
(function () {
    let pendenteSlug = '';

    function q(id) {
        return document.getElementById(id);
    }

    function ehMestre() {
        try {
            const perfil = String(
                (window.AuthService && AuthService.getPerfil && AuthService.getPerfil()) || ''
            )
                .trim()
                .toLowerCase();
            return perfil === 'mestre' || perfil === 'administrador';
        } catch (_e) {
            return false;
        }
    }

    function suplementoAtivo() {
        if (typeof window.t20GetSuplementoFichaAtivo === 'function') {
            return String(window.t20GetSuplementoFichaAtivo() || '')
                .trim()
                .toLowerCase() === 'herois_arton';
        }
        return false;
    }

    function wrap() {
        return q('t20DistincaoWrap');
    }

    function racaAtual() {
        return (
            (q('f_raca_select') && q('f_raca_select').value) ||
            (window.__t20LastPersonagemPayload &&
                window.__t20LastPersonagemPayload.ficha_json &&
                window.__t20LastPersonagemPayload.ficha_json.raca_tormenta_slug) ||
            ''
        );
    }

    async function carregarCatalogo() {
        const sel = q('t20DistincaoSlug');
        if (!sel || typeof TormentaRegrasService === 'undefined') return;
        const raca = racaAtual();
        try {
            const data = await new TormentaRegrasService().obterDistincoes({
                preRequisitoRaca: raca || undefined,
            });
            const rows = (data && data.distincoes) || [];
            const atual = pendenteSlug || sel.value;
            sel.innerHTML = '<option value="">— sem distinção —</option>';
            rows.forEach((d) => {
                const opt = document.createElement('option');
                opt.value = d.slug;
                opt.textContent = d.pagina ? `${d.nome} (HA p.${d.pagina})` : d.nome;
                sel.appendChild(opt);
            });
            if (atual && Array.from(sel.options).some((o) => o.value === atual)) {
                sel.value = atual;
            }
            pendenteSlug = '';
            await atualizarPoderes();
            atualizarHint();
            atualizarNomeAnterior();
        } catch (e) {
            console.warn('[t20-distincoes]', e);
        }
    }

    async function atualizarPoderes() {
        const host = q('t20DistincaoPoderes');
        const sel = q('t20DistincaoSlug');
        if (!host || !sel) return;
        const slug = sel.value;
        if (!slug) {
            host.hidden = true;
            host.innerHTML = '';
            return;
        }
        try {
            const data = await new TormentaRegrasService().obterDistincaoPoderes(slug);
            const poderes = (data && data.poderes) || [];
            if (!poderes.length) {
                host.hidden = false;
                host.innerHTML =
                    '<p class="t20-hint">Árvore de poderes desta distinção ainda não está no catálogo; use a remissão de página do livro.</p>';
                return;
            }
            const adquiridos = new Set(
                Array.isArray(window.__t20DistincaoPoderes) ? window.__t20DistincaoPoderes : []
            );
            host.hidden = false;
            host.innerHTML = poderes
                .map((p) => {
                    const checked = adquiridos.has(p.slug) ? ' checked' : '';
                    const pm = p.pm ? ` (${p.pm} PM)` : '';
                    return `<label class="t20-distincao-check"><input type="checkbox" data-poder="${p.slug}"${checked} /> ${p.nome}${pm}</label>`;
                })
                .join('');
        } catch (e) {
            console.warn('[t20-distincoes]', e);
        }
    }

    function poderesMarcados() {
        const host = q('t20DistincaoPoderes');
        if (!host) {
            return Array.isArray(window.__t20DistincaoPoderes) ? window.__t20DistincaoPoderes : [];
        }
        return Array.from(host.querySelectorAll('input[data-poder]:checked')).map(
            (el) => el.getAttribute('data-poder')
        );
    }

    function atualizarHint() {
        const hint = q('t20DistincaoHint');
        const sel = q('t20DistincaoSlug');
        if (!hint || !sel) return;
        const slug = sel.value;
        if (!slug) {
            hint.textContent = 'Admissão narrativa: o mestre confirma na mesa.';
            return;
        }
        hint.textContent = ehMestre()
            ? 'Pré-requisitos mecânicos são validados ao salvar. Só o mestre marca a admissão.'
            : 'Pré-requisitos mecânicos são validados ao salvar. A admissão só o mestre altera.';
        const adm = q('t20DistincaoAdmissao');
        if (adm) adm.disabled = !ehMestre();
    }

    function atualizarNomeAnterior() {
        const sel = q('t20DistincaoSlug');
        const nomeWrap = q('t20DistincaoNomeAnteriorWrap');
        if (nomeWrap) nomeWrap.hidden = !(sel && sel.value === 'cavaleiro_do_corvo');
    }

    function aplicarVisibilidade() {
        const el = wrap();
        if (!el) return;
        const on = suplementoAtivo();
        el.hidden = !on;
        if (on) void carregarCatalogo();
    }

    function lerPayload() {
        if (!suplementoAtivo()) return {};
        const sel = q('t20DistincaoSlug');
        const slug = sel && sel.value ? String(sel.value).trim() : '';
        if (!slug) return { distincao: null };
        const adm = q('t20DistincaoAdmissao');
        const nomeAnt = q('t20DistincaoNomeAnterior');
        const payload = {
            distincao: {
                slug,
                admissao_concluida: !!(adm && adm.checked),
                poderes_adquiridos: poderesMarcados(),
            },
        };
        if (slug === 'cavaleiro_do_corvo' && nomeAnt && nomeAnt.value.trim()) {
            payload.distincao.nome_anterior = nomeAnt.value.trim();
        }
        return payload;
    }

    function aplicarDoJson(fj) {
        const d = fj && fj.distincao && typeof fj.distincao === 'object' ? fj.distincao : null;
        window.__t20DistincaoPoderes =
            d && Array.isArray(d.poderes_adquiridos) ? d.poderes_adquiridos : [];
        pendenteSlug = d && d.slug ? String(d.slug) : '';
        const adm = q('t20DistincaoAdmissao');
        const nomeAnt = q('t20DistincaoNomeAnterior');
        if (adm) {
            adm.checked = !!(d && d.admissao_concluida);
            adm.disabled = !ehMestre();
        }
        if (nomeAnt) nomeAnt.value = d && d.nome_anterior ? String(d.nome_anterior) : '';
        aplicarVisibilidade();
        atualizarNomeAnterior();
        atualizarHint();
    }

    function bindOnce() {
        const sel = q('t20DistincaoSlug');
        if (sel && !sel.dataset.bound) {
            sel.dataset.bound = '1';
            sel.addEventListener('change', () => {
                atualizarNomeAnterior();
                void atualizarPoderes();
                atualizarHint();
            });
        }
        const raca = q('f_raca_select');
        if (raca && !raca.dataset.distincaoBound) {
            raca.dataset.distincaoBound = '1';
            raca.addEventListener('change', () => {
                if (suplementoAtivo()) void carregarCatalogo();
            });
        }
    }

    window.T20DistincoesV13 = {
        aplicarVisibilidade,
        aplicarDoJson,
        lerPayload,
        bindOnce,
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => {
            bindOnce();
            aplicarVisibilidade();
            const adm = q('t20DistincaoAdmissao');
            if (adm) adm.disabled = !ehMestre();
        });
    } else {
        bindOnce();
        aplicarVisibilidade();
        const adm = q('t20DistincaoAdmissao');
        if (adm) adm.disabled = !ehMestre();
    }
})();

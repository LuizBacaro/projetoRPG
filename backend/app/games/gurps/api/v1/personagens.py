"""HTTP — personagens GURPS (equivalente a combatentes na UI)."""

from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile
from sqlalchemy.orm import Session

from app.core.dependencies import get_file_service, get_gurps_personagem_service
from app.games.gurps.catalogs.bestiario_catalog import (
    filtrar_bestiario,
    obter_bestiario_por_slug,
)
from app.games.gurps.catalogs.equipamentos_lite import (
    carregar_catalogo_equipamentos_lite,
)
from app.games.gurps.catalogs.fantasy_catalog import carregar_catalogo_fantasy
from app.games.gurps.catalogs.lite_catalog import carregar_catalogo_lite_ficha
from app.games.gurps.catalogs.magias_catalog import carregar_catalogo_magias
from app.games.gurps.catalogs.montarias_catalog import carregar_catalogo_montarias
from app.games.gurps.catalogs.supers_catalog import carregar_catalogo_supers
from app.games.gurps.catalogs.veiculos_catalog import carregar_catalogo_veiculos
from app.games.gurps.schemas.personagem import (
    GurpsBestiarioImportRequest,
    GurpsFantasyImportRequest,
    GurpsPersonagemCreate,
    GurpsPersonagemResponse,
    GurpsPersonagemUpdate,
)
from app.games.gurps.services.personagem_service import GurpsPersonagemService
from app.services.file_service import FileService
from app.shared.core.database import get_db
from app.shared.core.deps import (
    get_usuario_atual,
    requer_dono_ou_admin_gurps_personagem,
    requer_game_gurps,
)
from app.shared.exceptions.custom_exceptions import (
    ArenaBaseException,
    DadosInvalidos,
    InvalidFileError,
)
from app.shared.models.usuario import Usuario

router = APIRouter(
    prefix="/gurps/personagens",
    tags=["GURPS — Personagens"],
    dependencies=[Depends(requer_game_gurps)],
)


@router.get("", response_model=List[GurpsPersonagemResponse])
def listar(
    tipo: Optional[str] = None,
    meus: bool = Query(False),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    response: Response = None,
    service: GurpsPersonagemService = Depends(get_gurps_personagem_service),
    usuario_atual: Usuario = Depends(get_usuario_atual),
):
    total = service.contar_todos(tipo, usuario=usuario_atual, apenas_meus=meus)
    if response is not None:
        response.headers["X-Total-Count"] = str(total)
        response.headers["X-Skip"] = str(skip)
        response.headers["X-Limit"] = str(limit)
    return service.listar_todos(
        tipo,
        usuario=usuario_atual,
        skip=skip,
        limit=limit,
        apenas_meus=meus,
    )


@router.get("/catalogo/pericias-lite")
def catalogo_pericias_lite(
    service: GurpsPersonagemService = Depends(get_gurps_personagem_service),
    _: Usuario = Depends(get_usuario_atual),
):
    return {"itens": service.catalogo_pericias_lite()}


def _cache_catalogo(response: Response) -> None:
    response.headers["Cache-Control"] = "private, max-age=60"


@router.get("/catalogo/lite-ficha")
def catalogo_lite_ficha(
    response: Response,
    db: Session = Depends(get_db),
    _: Usuario = Depends(get_usuario_atual),
):
    """Perícias, vantagens e desvantagens (curadoria Lite) + meta de custos em pontos (Basic Set) para a ficha."""
    _cache_catalogo(response)
    return carregar_catalogo_lite_ficha(db)


@router.get("/catalogo/magias")
def catalogo_magias(
    response: Response,
    _: Usuario = Depends(get_usuario_atual),
):
    """Grimório mecânico da lista de mágicas do Basic Set (custo, classe, pré-requisitos)."""
    _cache_catalogo(response)
    return carregar_catalogo_magias()


@router.get("/catalogo/equipamentos")
def catalogo_equipamentos(
    response: Response,
    _: Usuario = Depends(get_usuario_atual),
):
    """Armas, armaduras e escudos do GURPS Lite para a ficha e a arena."""
    _cache_catalogo(response)
    return carregar_catalogo_equipamentos_lite()


@router.get("/catalogo/montarias")
def catalogo_montarias(
    response: Response,
    _: Usuario = Depends(get_usuario_atual),
):
    """Montarias, animais de carga e familiares típicos para a ficha."""
    _cache_catalogo(response)
    return carregar_catalogo_montarias()


@router.get("/catalogo/veiculos")
def catalogo_veiculos(
    response: Response,
    _: Usuario = Depends(get_usuario_atual),
):
    """Veículos comuns das tabelas 4E para a caixa de Condução."""
    _cache_catalogo(response)
    return carregar_catalogo_veiculos()


@router.get("/catalogo/fantasy")
def catalogo_fantasy(
    response: Response,
    _: Usuario = Depends(get_usuario_atual),
):
    """Raças da ambientação GURPS Fantasy (Yrth) para a ficha."""
    _cache_catalogo(response)
    return carregar_catalogo_fantasy()


@router.get("/catalogo/supers")
def catalogo_supers(
    response: Response,
    _: Usuario = Depends(get_usuario_atual),
):
    """Super-vantagens mecânicas do módulo Supers (3E)."""
    _cache_catalogo(response)
    return carregar_catalogo_supers()


@router.get("/catalogo/bestiario")
def catalogo_bestiario(
    q: Optional[str] = None,
    classe: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=300),
    response: Response = None,
    _: Usuario = Depends(get_usuario_atual),
):
    """Criaturas do GURPS 4e Bestiário 1 (stats e página)."""
    itens, total = filtrar_bestiario(q, classe, skip=skip, limit=limit)
    if response is not None:
        response.headers["X-Total-Count"] = str(total)
        response.headers["X-Skip"] = str(skip)
        response.headers["X-Limit"] = str(limit)
    return {"itens": itens, "total": total}


@router.get("/catalogo/bestiario/{slug}")
def catalogo_bestiario_detalhe(
    slug: str,
    _: Usuario = Depends(get_usuario_atual),
):
    row = obter_bestiario_por_slug(slug)
    if not row:
        raise HTTPException(
            status_code=404, detail="Criatura não encontrada no bestiário"
        )
    return row


@router.post(
    "/importar-bestiario",
    response_model=GurpsPersonagemResponse,
    status_code=201,
)
def importar_bestiario(
    payload: GurpsBestiarioImportRequest,
    service: GurpsPersonagemService = Depends(get_gurps_personagem_service),
    usuario_atual: Usuario = Depends(get_usuario_atual),
):
    try:
        return service.importar_do_bestiario(
            usuario_atual, payload.slug, payload.nome, payload.base_slug
        )
    except (ArenaBaseException, DadosInvalidos) as e:
        code = getattr(e, "status_code", 422)
        raise HTTPException(status_code=code, detail=getattr(e, "message", str(e)))


@router.post(
    "/importar-fantasy-criatura",
    response_model=GurpsPersonagemResponse,
    status_code=201,
)
def importar_fantasy_criatura(
    payload: GurpsFantasyImportRequest,
    service: GurpsPersonagemService = Depends(get_gurps_personagem_service),
    usuario_atual: Usuario = Depends(get_usuario_atual),
):
    try:
        return service.importar_fantasy_criatura(
            usuario_atual, payload.slug, payload.nome
        )
    except (ArenaBaseException, DadosInvalidos) as e:
        code = getattr(e, "status_code", 422)
        raise HTTPException(status_code=code, detail=getattr(e, "message", str(e)))


@router.post(
    "/importar-fantasy-template",
    response_model=GurpsPersonagemResponse,
    status_code=201,
)
def importar_fantasy_template(
    payload: GurpsFantasyImportRequest,
    service: GurpsPersonagemService = Depends(get_gurps_personagem_service),
    usuario_atual: Usuario = Depends(get_usuario_atual),
):
    try:
        return service.importar_fantasy_template(
            usuario_atual, payload.slug, payload.nome
        )
    except (ArenaBaseException, DadosInvalidos) as e:
        code = getattr(e, "status_code", 422)
        raise HTTPException(status_code=code, detail=getattr(e, "message", str(e)))


@router.get("/{personagem_id}", response_model=GurpsPersonagemResponse)
def obter(
    personagem_id: int,
    service: GurpsPersonagemService = Depends(get_gurps_personagem_service),
    _: Usuario = Depends(requer_dono_ou_admin_gurps_personagem),
):
    try:
        ent = service.obter_por_id(personagem_id)
        return service._para_resposta(ent)
    except ArenaBaseException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.post("", response_model=GurpsPersonagemResponse, status_code=201)
def criar(
    payload: GurpsPersonagemCreate,
    service: GurpsPersonagemService = Depends(get_gurps_personagem_service),
    usuario_atual: Usuario = Depends(get_usuario_atual),
):
    try:
        return service.criar(usuario_atual, payload)
    except (ArenaBaseException, DadosInvalidos) as e:
        code = getattr(e, "status_code", 422)
        raise HTTPException(status_code=code, detail=getattr(e, "message", str(e)))


@router.patch("/{personagem_id}", response_model=GurpsPersonagemResponse)
def atualizar(
    personagem_id: int,
    payload: GurpsPersonagemUpdate,
    service: GurpsPersonagemService = Depends(get_gurps_personagem_service),
    _: Usuario = Depends(requer_dono_ou_admin_gurps_personagem),
):
    try:
        return service.atualizar(personagem_id, payload)
    except ArenaBaseException as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.post("/{personagem_id}/foto", response_model=GurpsPersonagemResponse)
def upload_foto(
    personagem_id: int,
    foto: UploadFile = File(...),
    service: GurpsPersonagemService = Depends(get_gurps_personagem_service),
    file_service: FileService = Depends(get_file_service),
    _: Usuario = Depends(requer_dono_ou_admin_gurps_personagem),
):
    """Envia retrato (mesmo fluxo de arquivo que combatentes D&D 3.5)."""
    if not foto.filename:
        raise HTTPException(status_code=400, detail="Nenhum arquivo enviado")
    try:
        ent = service.obter_por_id(personagem_id)
        if ent.foto_url:
            file_service.deletar_arquivo(ent.foto_url)
        url = file_service.salvar_arquivo(foto)
        return service.atualizar(personagem_id, GurpsPersonagemUpdate(foto_url=url))
    except InvalidFileError as e:
        raise HTTPException(status_code=400, detail=e.message)

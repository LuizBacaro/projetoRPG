/**
 * Poderes v1.3 — filtro por categoria, custo PM, ativação e catálogo Heróis de Arton.
 */
(function (global) {
    'use strict';

    const SUPLEMENTO_HA =
        global.T20RegraVersao && global.T20RegraVersao.SUPLEMENTO_HEROIS_ARTON
            ? global.T20RegraVersao.SUPLEMENTO_HEROIS_ARTON
            : 'herois_arton';

    const CATEGORIAS_SO_HA = ['raca', 'treinador', 'grupo', 'distincao', 'classe'];

    const CATEGORIAS = [
        { slug: '', label: 'Todas as categorias' },
        { slug: 'geral', label: 'Gerais' },
        { slug: 'combate', label: 'Combate' },
        { slug: 'destino', label: 'Destino' },
        { slug: 'magia', label: 'Magia' },
        { slug: 'concedido', label: 'Concedidos' },
        { slug: 'tormenta', label: 'Tormenta' },
        { slug: 'classe', label: 'Classe' },
        { slug: 'raca', label: 'Raça (HA)' },
        { slug: 'treinador', label: 'Treinador (HA)' },
        { slug: 'grupo', label: 'Grupo (HA)' },
        { slug: 'distincao', label: 'Distinção (HA)' },
    ];

    function q(id) {
        return document.getElementById(id);
    }

    function categoriaSelecionada() {
        const cat = q('talentosMbCategoriaV13');
        return cat ? String(cat.value || '').trim().toLowerCase() : '';
    }

    function isCategoriaSoHa(slug) {
        return CATEGORIAS_SO_HA.indexOf(String(slug || '').trim().toLowerCase()) >= 0;
    }

    function isV13() {
        return (
            global.T20RegraVersao &&
            typeof global.getRegraVersaoAtiva === 'function' &&
            global.T20RegraVersao.isV13(global.getRegraVersaoAtiva())
        );
    }

    function isHaAtivo() {
        if (typeof global.t20GetSuplementoFichaAtivo === 'function') {
            return global.t20GetSuplementoFichaAtivo() === SUPLEMENTO_HA;
        }
        return false;
    }

    function labelCategoria(slug) {
        const s = String(slug || '').trim().toLowerCase();
        const row = CATEGORIAS.find((c) => c.slug === s);
        return row ? row.label : slug || '';
    }

    function getSlugsFicha() {
        const racaRaw = (q('f_raca_select') && q('f_raca_select').value) || '';
        const raca = racaRaw === '__livre__' ? '' : String(racaRaw).trim().toLowerCase();
        const classes = new Set();
        if (global.T20MulticlasseV13 && typeof global.T20MulticlasseV13.niveisEfetivosParaPm === 'function') {
            (global.T20MulticlasseV13.niveisEfetivosParaPm() || []).forEach((row) => {
                const cs = String((row && row.slug) || '').trim().toLowerCase();
                if (cs) classes.add(cs);
            });
        } else {
            const main = ((q('f_classe_mb') && q('f_classe_mb').value) || '').trim().toLowerCase();
            if (main) classes.add(main);
        }
        return { raca, classes: [...classes], distincao: distincaoFicha() };
    }

    function classeAtendeExigencia(classeExigida, classesFicha) {
        const req = String(classeExigida || '').trim().toLowerCase();
        if (!req) return true;
        return (classesFicha || []).some(
            (c) => c === req || (req === 'treinador' && c.startsWith('treinador'))
        );
    }

    function distincaoFicha() {
        if (
            global.T20DistincoesV13 &&
            typeof global.T20DistincoesV13.lerPayload === 'function'
        ) {
            const payload = global.T20DistincoesV13.lerPayload() || {};
            if (payload.distincao && typeof payload.distincao === 'object') {
                return payload.distincao;
            }
        }
        const fj =
            global.__t20LastPersonagemPayload &&
            global.__t20LastPersonagemPayload.ficha_json;
        if (fj && fj.distincao && typeof fj.distincao === 'object') {
            return fj.distincao;
        }
        return null;
    }

    function poderElegivelParaFicha(item, ctx) {
        if (!item || item.fonte_catalogo !== SUPLEMENTO_HA) return true;
        const cat = String(item.categoria_v13 || '').trim().toLowerCase();
        if (cat === 'distincao' || item.distincao_slug) {
            const d = ctx.distincao;
            if (!d || !d.admissao_concluida) return false;
            const slugItem = String(item.distincao_slug || '').trim().toLowerCase();
            const slugFicha = String(d.slug || '').trim().toLowerCase();
            if (slugItem && slugFicha && slugItem !== slugFicha) return false;
            return true;
        }
        const racaReq = String(item.raca_exigida || '').trim().toLowerCase();
        if (racaReq && racaReq !== ctx.raca) return false;
        const classeReq = String(item.classe_exigida || '').trim().toLowerCase();
        if (classeReq && !classeAtendeExigencia(classeReq, ctx.classes)) return false;
        return true;
    }

    function filtrarItensElegiveis(itens) {
        const ctx = getSlugsFicha();
        return (itens || []).filter((it) => poderElegivelParaFicha(it, ctx));
    }

    function somenteElegiveisHaAtivo() {
        const cb = q('talentosMbHaSomenteElegiveis');
        return !!(cb && cb.checked && isHaAtivo());
    }

    function montarFiltroCategoriaModal() {
        const host = q('talentosMbControlesV13');
        const sel = q('talentosMbCategoriaV13');
        if (!host || !sel) return;
        if (!isV13()) {
            host.style.display = 'none';
            return;
        }
        host.style.display = '';
        if (sel.options.length > 1) return;
        CATEGORIAS.forEach((c) => {
            const op = document.createElement('option');
            op.value = c.slug;
            op.textContent = c.label;
            sel.appendChild(op);
        });
    }

    function montarControlesHaModal() {
        const host = q('talentosMbHaControles');
        if (!host) return;
        if (!isV13() || !isHaAtivo()) {
            host.style.display = 'none';
            return;
        }
        host.style.display = '';
        if (host.dataset.boundHa) return;
        host.dataset.boundHa = '1';
        const cb = q('talentosMbHaSomenteElegiveis');
        if (cb) {
            cb.addEventListener('change', () => {
                if (typeof global.carregarTalCatalogoTormenta === 'function') {
                    global.carregarTalCatalogoTormenta(true);
                }
            });
        }
    }

    function atualizarHintCategoriaHa() {
        const hint = q('talentosMbHaBrowseHint');
        const cat = categoriaSelecionada();
        const show = isV13() && isCategoriaSoHa(cat) && !isHaAtivo();
        if (hint) {
            hint.style.display = show ? '' : 'none';
            return;
        }
        if (!show) return;
        const host = q('talentosMbControlesV13');
        if (!host || !host.parentNode) return;
        const el = document.createElement('p');
        el.id = 'talentosMbHaBrowseHint';
        el.className = 't20-hint';
        el.style.margin = '0.35rem 0 0';
        el.textContent =
            'Catálogo Heróis de Arton (consulta). Para vincular à ficha, ative o suplemento HA.';
        host.parentNode.insertBefore(el, host.nextSibling);
    }

    function atualizarUiModalHa() {
        montarControlesHaModal();
        atualizarHintCategoriaHa();
        const sub = q('subModalGerenciarTalentos');
        if (sub && isV13() && isHaAtivo()) {
            sub.innerHTML =
                'Catálogo v1.3 + <strong>Heróis de Arton</strong> (classe, gerais, raça, grupo). Use categoria ou «só elegíveis» para filtrar. <span class="t20-hint">Esc fecha.</span>';
        }
    }

    function paramsCatalogoPoderes(base) {
        const p = Object.assign({}, base || {});
        const cat = isV13() ? categoriaSelecionada() : '';
        if (cat) p.categoria_v13 = cat;
        // Categorias só-HA precisam do merge do suplemento mesmo sem game_suplemento na ficha.
        if (isHaAtivo() || isCategoriaSoHa(cat)) {
            p.suplemento = SUPLEMENTO_HA;
            if (somenteElegiveisHaAtivo()) {
                p.limit = Math.max(Number(p.limit) || 25, 200);
            }
        }
        const d = distincaoFicha();
        if (d && d.slug && (cat === 'classe' || cat === 'distincao' || !cat)) {
            p.distincao = String(d.slug).trim();
        }
        return p;
    }

    function mensagemCatalogoVazio(categoria, totalApi) {
        const cat = String(categoria || '').trim().toLowerCase();
        const d = distincaoFicha();
        if (
            (cat === 'distincao' || cat === 'classe') &&
            d &&
            d.slug &&
            !d.admissao_concluida &&
            somenteElegiveisHaAtivo()
        ) {
            return 'Conclua a admissão da distinção para escolher os poderes.';
        }
        if (cat === 'distincao') {
            return 'Nenhum poder de Distinção no catálogo ainda (HA).';
        }
        if (totalApi === 0 && isCategoriaSoHa(cat)) {
            return 'Nenhum poder nesta categoria HA. Confira o filtro ou a busca.';
        }
        if (totalApi === 0) {
            return 'Nenhum poder nesta categoria.';
        }
        return 'Nenhum poder elegível com os filtros atuais (raça/classe da ficha).';
    }

    function posProcessarItensCatalogo(itens) {
        if (!somenteElegiveisHaAtivo()) return itens || [];
        return filtrarItensElegiveis(itens);
    }

    function badgeHaHtml(item) {
        if (!item || item.fonte_catalogo !== SUPLEMENTO_HA) return '';
        const parts = ['HA'];
        if (item.raca_exigida) parts.push(`raça: ${item.raca_exigida}`);
        if (item.classe_exigida) parts.push(`classe: ${item.classe_exigida}`);
        return `<span class="talento-linha-secao t20-poder-ha-badge" title="Heróis de Arton">${parts.join(' · ')}</span>`;
    }

    function atualizarPmNaFicha(depois, max) {
        const el = q('fichaPm');
        if (!el) return;
        const s = `${depois} / ${max}`;
        if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') el.value = s;
        else el.textContent = s;
    }

    async function ativarPoder(vinculoId, custoPm) {
        const fid = q('fichaId') && q('fichaId').value;
        if (!fid) throw new Error('Salve a ficha antes de ativar poderes.');
        const svc = new TormentaPersonagemService();
        const res = await svc.ativarPoder(fid, { vinculo_id: vinculoId, custo_pm: custoPm });
        atualizarPmNaFicha(res.pa_atual_depois, res.pa_max);
        if (global.Toast && global.Toast.success) {
            global.Toast.success(
                `${res.nome}: −${res.custo_pm} PM (restam ${res.pa_atual_depois}/${res.pa_max}).`
            );
        }
        return res;
    }

    function decorarLinha(row, opts) {
        if (!row || !isV13()) return;
        const o = opts || {};
        const custo = Number(o.custo_pm);
        if (!Number.isFinite(custo) || custo <= 0 || !o.vinculoId) return;
        if (row.querySelector('.t20-poder-ativar-btn')) return;

        const badge = document.createElement('span');
        badge.className = 't20-hint t20-poder-pm-badge';
        badge.style.marginLeft = '0.35rem';
        badge.textContent = `${custo} PM`;
        const inp = row.querySelector('.t20-tal-nome');
        if (inp && inp.parentNode) inp.parentNode.insertBefore(badge, inp.nextSibling);

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'tormenta-btn t20-poder-ativar-btn';
        btn.textContent = 'Ativar';
        btn.title = `Gasta ${custo} PM ao ativar`;
        btn.addEventListener('click', async () => {
            btn.disabled = true;
            try {
                await ativarPoder(o.vinculoId, custo);
            } catch (e) {
                if (global.Toast && global.Toast.error) {
                    global.Toast.error(e.message || 'Erro ao ativar poder');
                }
            } finally {
                btn.disabled = false;
            }
        });
        const pick = row.querySelector('.t20-eq-pick');
        if (pick && pick.parentNode) {
            pick.parentNode.insertBefore(btn, pick);
        } else {
            row.appendChild(btn);
        }
    }

    function wireModalFiltro() {
        if (global.__t20PoderesV13ModalBound) return;
        global.__t20PoderesV13ModalBound = true;
        q('talentosMbCategoriaV13')?.addEventListener('change', () => {
            atualizarHintCategoriaHa();
            if (typeof global.carregarTalCatalogoTormenta === 'function') {
                global.carregarTalCatalogoTormenta(true);
            }
        });
    }

    function coletarNomesPoderesFicha() {
        const nomes = [];
        document.querySelectorAll('#t20FichaTalentosMb .t20-tal-nome').forEach((inp) => {
            const v = (inp.value || '').trim();
            if (v.length >= 2) nomes.push(v);
        });
        return nomes;
    }

    async function validarAntesDeAdicionar(nome, getContext) {
        if (!isV13()) return { valido: true };
        const ctx = typeof getContext === 'function' ? getContext() : null;
        if (!ctx) return { valido: true };
        const regras = new TormentaRegrasService();
        const res = await regras.validarPreRequisitosPoder({
            nome_poder: nome,
            regra_versao: 'v13',
            nivel: ctx.nivel,
            for_valor: ctx.for_valor,
            des_valor: ctx.des_valor,
            con_valor: ctx.con_valor,
            int_valor: ctx.int_valor,
            sab_valor: ctx.sab_valor,
            car_valor: ctx.car_valor,
            ficha_json: ctx.ficha_json,
            poderes_escolhidos: ctx.poderes_escolhidos || [],
        });
        if (!res.valido && global.Toast && global.Toast.error) {
            const msg =
                res.motivo ||
                (res.faltando || []).map((f) => f.descricao).filter(Boolean).join('; ') ||
                'Pré-requisitos não atendidos';
            global.Toast.error(`«${nome}»: ${msg}`);
        }
        return res;
    }

    function init() {
        montarFiltroCategoriaModal();
        montarControlesHaModal();
        wireModalFiltro();
    }

    global.T20PoderesV13 = {
        init,
        decorarLinha,
        paramsCatalogoPoderes,
        posProcessarItensCatalogo,
        badgeHaHtml,
        filtrarItensElegiveis,
        poderElegivelParaFicha,
        atualizarUiModalHa,
        labelCategoria,
        validarAntesDeAdicionar,
        coletarNomesPoderesFicha,
        isHaAtivo,
        isCategoriaSoHa,
        mensagemCatalogoVazio,
        CATEGORIAS,
        CATEGORIAS_SO_HA,
        SUPLEMENTO_HA,
    };
})(typeof window !== 'undefined' ? window : globalThis);

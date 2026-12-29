/**
 * Ficha GURPS — layout da Arena + extras locais (localStorage).
 */
(function () {
    const svc = new GurpsPersonagemService();
    const params = new URLSearchParams(window.location.search);
    const id = params.get('id');
    const el = (sel) => document.querySelector(sel);

    const localKey = () => `gurps_ficha_local_${id || 'novo'}`;

    /** Retrato pendente (ficha ainda sem id) ou pré-visualização após escolher arquivo. */
    let pendingPortrait = null;
    let equipModalTipo = 'armas';

    function resolvePortraitUrl(url) {
        if (!url) return '';
        const s = String(url);
        if (s.startsWith('http://') || s.startsWith('https://') || s.startsWith('data:')) return s;
        if (s.startsWith('/')) return s;
        return `/${s}`;
    }

    function revokePendingPortrait() {
        if (pendingPortrait?.previewUrl) {
            URL.revokeObjectURL(pendingPortrait.previewUrl);
        }
        pendingPortrait = null;
    }

    function applyPortraitDisplay(src) {
        const img = el('#fg_portrait_img');
        const ph = el('#fg_portrait_ph');
        if (!img) return;
        if (src) {
            img.src = src;
            img.hidden = false;
            if (ph) ph.hidden = true;
        } else {
            img.removeAttribute('src');
            img.hidden = true;
            if (ph) ph.hidden = false;
        }
    }

    function updatePortraitHint() {
        const hint = el('#fg_portrait_hint_noid');
        if (!hint) return;
        hint.hidden = !!id;
    }

    async function onPortraitFileSelected(file) {
        if (!file || !String(file.type || '').startsWith('image/')) {
            Toast.error('Escolha um arquivo de imagem');
            return;
        }
        revokePendingPortrait();
        const previewUrl = URL.createObjectURL(file);
        pendingPortrait = { file, previewUrl };
        applyPortraitDisplay(previewUrl);

        const hint = el('#fg_portrait_hint_noid');
        if (!id) {
            if (hint) hint.hidden = false;
            return;
        }
        if (hint) hint.hidden = true;
        try {
            const updated = await svc.enviarFoto(Number(id), file);
            URL.revokeObjectURL(previewUrl);
            pendingPortrait = null;
            applyPortraitDisplay(updated.foto_url ? resolvePortraitUrl(updated.foto_url) : '');
            Toast.success('Retrato atualizado');
        } catch (e) {
            Toast.error(e.message || 'Falha no envio do retrato');
        }
    }

    function num(id, d = 0) {
        const v = el(id);
        if (!v || v.value === '') return d;
        const n = Number(v.value);
        return Number.isFinite(n) ? n : d;
    }

    function str(id) {
        const v = el(id);
        return v ? String(v.value || '').trim() : '';
    }

    function dec(id, d = '5.00') {
        const v = str(id);
        return v || d;
    }

    function optInt(sel) {
        const raw = str(sel);
        if (!raw) return null;
        const n = Number(raw);
        return Number.isFinite(n) ? n : null;
    }

    /**
     * Tabela ST → (thr, sw) — espelho de `backend/app/games/gurps/core/dano_st.py` (`dano_thr_sw_por_st`).
     */
    const GURPS_ST_DANO_THR_SW = {
        1: ['1d-6', '1d-5'],
        2: ['1d-6', '1d-5'],
        3: ['1d-5', '1d-4'],
        4: ['1d-5', '1d-4'],
        5: ['1d-4', '1d-3'],
        6: ['1d-4', '1d-3'],
        7: ['1d-3', '1d-2'],
        8: ['1d-3', '1d-2'],
        9: ['1d-2', '1d-1'],
        10: ['1d-2', '1d'],
        11: ['1d-1', '1d+1'],
        12: ['1d-1', '1d+2'],
        13: ['1d', '2d-1'],
        14: ['1d', '2d'],
        15: ['1d+1', '2d+1'],
        16: ['1d+1', '2d+2'],
        17: ['1d+2', '3d-1'],
        18: ['1d+2', '3d'],
        19: ['2d-1', '3d+1'],
        20: ['2d-1', '3d+2'],
        21: ['2d', '4d-1'],
        22: ['2d', '4d'],
        23: ['2d+1', '4d+1'],
        24: ['2d+1', '4d+2'],
        25: ['2d+2', '5d-1'],
        26: ['2d+2', '5d'],
        27: ['3d-1', '5d+1'],
        28: ['3d-1', '5d+1'],
        29: ['3d', '5d+2'],
        30: ['3d', '6d-1'],
    };

    function danoThrSwPorSt(st) {
        let s = Math.trunc(Number(st));
        if (!Number.isFinite(s) || s < 1) s = 1;
        else if (s > 30) s = 30;
        return GURPS_ST_DANO_THR_SW[s];
    }

    function aplicarDanoThrSwPorSt() {
        const st = num('#fg_st_valor', 10);
        const pair = danoThrSwPorSt(st);
        if (!pair) return;
        const [thr, sw] = pair;
        const imp = el('#fg_dano_imp');
        const bal = el('#fg_dano_bal');
        if (imp) imp.value = thr;
        if (bal) bal.value = sw;
    }

    /** Lite: PV máx = ST; PV atual = min(atual, novo máx) se preenchido (como `personagem_service.atualizar`). */
    function aplicarPvMaxPorSt() {
        if (num('#fg_hp_custo', 0) !== 0) return;
        const st = Math.trunc(num('#fg_st_valor', 10));
        if (!Number.isFinite(st)) return;
        const hpVal = el('#fg_hp_valor');
        if (hpVal) hpVal.value = String(st);
        const hpAt = el('#fg_hp_atual');
        if (hpAt && hpAt.value !== '') {
            const cur = Number(hpAt.value);
            if (Number.isFinite(cur)) hpAt.value = String(Math.min(cur, st));
        }
    }

    /** Lite: FAD máx = HT; FAD atual = min(atual, novo máx) se preenchido. */
    function aplicarFadMaxPorHt() {
        if (num('#fg_fp_custo', 0) !== 0) return;
        const ht = Math.trunc(num('#fg_ht_valor', 10));
        if (!Number.isFinite(ht)) return;
        const fpVal = el('#fg_fp_valor');
        if (fpVal) fpVal.value = String(ht);
        const fpAt = el('#fg_fp_atual');
        if (fpAt && fpAt.value !== '') {
            const cur = Number(fpAt.value);
            if (Number.isFinite(cur)) fpAt.value = String(Math.min(cur, ht));
        }
    }

    /**
     * Custos em pontos — GURPS 4e Basic Set (Módulo Personagens / Characters):
     * ST/HT ±10 por nível vs 10; DX/IQ ±20; PV vs ST ×2; PF vs HT ×3; Vontade/Percepção vs IQ ×5.
     * Roda após sync “grátis” de PV/FAD/VON/PER para recalcular `*_custo` e refletir desvios.
     */
    function aplicarCustosXpBasicSet() {
        const st = Math.trunc(num('#fg_st_valor', 10));
        const dx = Math.trunc(num('#fg_dx_valor', 10));
        const iq = Math.trunc(num('#fg_iq_valor', 10));
        const ht = Math.trunc(num('#fg_ht_valor', 10));
        const hp = Math.trunc(num('#fg_hp_valor', 10));
        const fp = Math.trunc(num('#fg_fp_valor', 10));
        const will = Math.trunc(num('#fg_will_valor', 10));
        const per = Math.trunc(num('#fg_per_valor', 10));
        const setC = (sel, v) => {
            const n = el(sel);
            if (n) n.value = String(v);
        };
        if (![st, dx, iq, ht].every(Number.isFinite)) return;
        setC('#fg_st_custo', (st - 10) * 10);
        setC('#fg_ht_custo', (ht - 10) * 10);
        setC('#fg_dx_custo', (dx - 10) * 20);
        setC('#fg_iq_custo', (iq - 10) * 20);
        if (Number.isFinite(hp)) setC('#fg_hp_custo', (hp - st) * 2);
        if (Number.isFinite(fp)) setC('#fg_fp_custo', (fp - ht) * 3);
        if (Number.isFinite(will)) setC('#fg_will_custo', (will - iq) * 5);
        if (Number.isFinite(per)) setC('#fg_per_custo', (per - iq) * 5);
    }

    /** Lite: Vontade = IQ; Percepção = IQ (só se custo XP da linha = 0). */
    function aplicarVonPerPorIq() {
        const iq = Math.trunc(num('#fg_iq_valor', 10));
        if (!Number.isFinite(iq)) return;
        if (num('#fg_will_custo', 0) === 0) {
            const w = el('#fg_will_valor');
            if (w) w.value = String(iq);
        }
        if (num('#fg_per_custo', 0) === 0) {
            const p = el('#fg_per_valor');
            if (p) p.value = String(iq);
        }
    }

    function onStValorInput() {
        aplicarDerivadosGurpsLiteFicha();
        const levantar = el('#fg_st_levantar');
        if (levantar && !String(levantar.value || '').trim()) {
            levantar.value = String(Math.trunc(num('#fg_st_valor', 10)));
        }
    }

    function onHtValorInput() {
        aplicarDerivadosGurpsLiteFicha();
    }

    /**
     * GURPS Lite (igual ao backend):
     * VB = (HT + DX) / 4; deslocamento = floor(VB); esquiva = floor(VB) + 3.
     * Não sobrescreve se `velocidade_custo` > 0 (VB comprado com pontos).
     */
    function aplicarVelocidadeBasicaDerivada() {
        if (num('#fg_vel_custo', 0) > 0) return;
        const ht = num('#fg_ht_valor', 10);
        const dx = num('#fg_dx_valor', 10);
        const vb = (ht + dx) / 4;
        if (!Number.isFinite(vb)) return;
        const velInp = el('#fg_vel_valor');
        if (velInp) velInp.value = vb.toFixed(2);
        const mov = Math.floor(vb + 1e-9);
        const movInp = el('#fg_mov_valor');
        if (movInp) movInp.value = String(mov);
        const esqInp = el('#fg_esquiva');
        if (esqInp) esqInp.value = String(mov + 3);
    }

    /** Soma XP da grade (ST/DX/IQ/HT + PV/PER/VON/FAD + VB/Desl. se comprados) → campo “Atributos” do resumo. */
    function sincronizarPontosAtributosResumo() {
        const custos = [
            '#fg_st_custo',
            '#fg_dx_custo',
            '#fg_iq_custo',
            '#fg_ht_custo',
            '#fg_hp_custo',
            '#fg_per_custo',
            '#fg_will_custo',
            '#fg_fp_custo',
            '#fg_vel_custo',
            '#fg_mov_custo',
        ];
        let sum = 0;
        custos.forEach((sel) => {
            sum += num(sel, 0);
        });
        const inp = el('#fg_pt_attr');
        if (inp) inp.value = String(Math.trunc(sum));
    }

    function ehFichaBestiario() {
        return Boolean(
            window.__gurpsBestiarioSlug || window.__gurpsFantasyCriaturaSlug
        );
    }

    /** Recalcula na ficha o que o backend deriva (Lite). */
    function aplicarDerivadosGurpsLiteFicha() {
        /* Sincronizar valores “grátis” antes de recalcular XP (evita custo negativo ao subir ST/IQ). */
        if (!ehFichaBestiario()) {
            aplicarPvMaxPorSt();
            aplicarFadMaxPorHt();
            aplicarVonPerPorIq();
            aplicarVelocidadeBasicaDerivada();
            aplicarDanoThrSwPorSt();
        }
        aplicarCustosXpBasicSet();
        sincronizarPontosAtributosResumo();
        atualizarResumoPontosListas();
        atualizarCargaFicha();
        atualizarDefesasEquipamento();
    }

    function tipoFromCatalogSkill(s) {
        if (!s) return '';
        const b = String(s.atributo_base || '').toUpperCase();
        const dRaw = String(s.dificuldade || 'M');
        const d = dRaw === 'F' ? 'F' : dRaw === 'D' || dRaw === 'VD' ? 'D' : 'M';
        return `${b}/${d}`;
    }

    function parseTipoPericia(tipoRaw) {
        const raw = String(tipoRaw || '').trim().toUpperCase();
        if (!raw) return null;
        const [attrRaw, difRaw] = raw.split('/').map((x) => String(x || '').trim());
        const attrMap = { ST: 'st', DX: 'dx', IQ: 'iq', HT: 'ht', PER: 'per', VON: 'will' };
        const attrKey = attrMap[attrRaw];
        if (!attrKey) return null;
        const dif = difRaw === 'F' || difRaw === 'D' || difRaw === 'VD' ? 'D' : 'M';
        return { attrKey, dif };
    }

    function valorAtributoParaPericia(attrKey) {
        if (attrKey === 'st') return Math.trunc(num('#fg_st_valor', 10));
        if (attrKey === 'dx') return Math.trunc(num('#fg_dx_valor', 10));
        if (attrKey === 'iq') return Math.trunc(num('#fg_iq_valor', 10));
        if (attrKey === 'ht') return Math.trunc(num('#fg_ht_valor', 10));
        if (attrKey === 'per') return Math.trunc(num('#fg_per_valor', 10));
        if (attrKey === 'will') return Math.trunc(num('#fg_will_valor', 10));
        return 10;
    }

    function custoPericiaPorNh(attr, dif, nh) {
        if (!Number.isFinite(attr) || !Number.isFinite(nh)) return 0;
        const rel = nh - attr;
        // GURPS 4e: progressão por dificuldade.
        const mapM = new Map([[-1, 1], [0, 2], [1, 4]]);
        const mapD = new Map([[-2, 1], [-1, 2], [0, 4], [1, 8]]);
        const map = dif === 'D' ? mapD : mapM;
        if (map.has(rel)) return map.get(rel);
        const minRel = dif === 'D' ? -2 : -1;
        if (rel < minRel) return 0;
        const baseCost = dif === 'D' ? 8 : 4;
        const extraSteps = rel - 1;
        return baseCost + Math.max(0, extraSteps) * 4;
    }

    function recalcularCustoLinhaPericia(row) {
        if (!row) return;
        const tipoInp = row.querySelector('.fg-per-tipo');
        const nhInp = row.querySelector('.fg-per-nh');
        const custoInp = row.querySelector('.fg-per-custo');
        if (!tipoInp || !nhInp || !custoInp) return;
        const info = parseTipoPericia(tipoInp.value);
        const nh = Number(nhInp.value || 0);
        if (!info || !Number.isFinite(nh)) {
            tipoInp.classList.add('is-invalid');
            tipoInp.title = 'Use formato como DX/M, IQ/D, HT/M, ST/D, PER/M ou VON/M';
            custoInp.value = '0';
            return;
        }
        tipoInp.classList.remove('is-invalid');
        tipoInp.removeAttribute('title');
        const attr = valorAtributoParaPericia(info.attrKey);
        custoInp.value = String(custoPericiaPorNh(attr, info.dif, Math.trunc(nh)));
    }

    function recalcularCustosPericiasVisiveis() {
        document.querySelectorAll('.fg-row-per').forEach(recalcularCustoLinhaPericia);
        atualizarResumoPontosListas();
    }

    async function popularDatalistsLite() {
        try {
            const data = await svc.catalogoLiteFicha();
            const fill = (id, names) => {
                const dl = el(id);
                if (!dl) return;
                dl.innerHTML = '';
                names.forEach((n) => {
                    const o = document.createElement('option');
                    o.value = n;
                    dl.appendChild(o);
                });
            };
            fill('#dlGurpsLitePericias', (data.pericias || []).map((x) => x.nome));
            fill('#dlGurpsLiteVantagens', (data.vantagens || []).map((x) => x.nome));
            fill('#dlGurpsLiteDesvantagens', (data.desvantagens || []).map((x) => x.nome));
            window.__gurpsLiteCatalogo = data;
        } catch (e) {
            console.warn('Catálogo Lite', e);
        }
        try {
            const grimorio = await svc.catalogoMagias();
            window.__gurpsGrimorio = grimorio;
            const dl = el('#dlGurpsMagias');
            if (dl) {
                dl.innerHTML = '';
                (grimorio.itens || []).forEach((item) => {
                    const o = document.createElement('option');
                    o.value = item.nome;
                    dl.appendChild(o);
                });
            }
        } catch (e) {
            console.warn('Grimório', e);
        }
        try {
            const supers = await svc.catalogoSupers();
            window.__gurpsSupers = supers;
            const dl = el('#dlGurpsSupers');
            if (dl) {
                dl.innerHTML = '';
                (supers.vantagens || []).forEach((item) => {
                    const o = document.createElement('option');
                    o.value = item.nome;
                    dl.appendChild(o);
                });
            }
            const fillDl = (sel, itens) => {
                const list = el(sel);
                if (!list) return;
                list.innerHTML = '';
                (itens || []).forEach((item) => {
                    const o = document.createElement('option');
                    o.value = item.nome;
                    list.appendChild(o);
                });
            };
            fillDl('#dlGurpsSupersPoderes', supers.poderes);
            fillDl('#dlGurpsSupersAmpl', supers.amplificacoes);
            fillDl('#dlGurpsSupersLimit', supers.limitacoes);
        } catch (e) {
            console.warn('Supers', e);
        }
    }

    function itemGrimorio(nome) {
        const itens = (window.__gurpsGrimorio && window.__gurpsGrimorio.itens) || [];
        const alvo = String(nome || '').trim().toLowerCase();
        return itens.find((x) => String(x.nome || '').trim().toLowerCase() === alvo) || null;
    }

    function atualizarHintMagia(row) {
        const hint = el('#fg_mag_prereq_hint');
        if (!hint || !row) return;
        const item = itemGrimorio(row.querySelector('.fg-mag-nome')?.value);
        if (!item) {
            hint.hidden = true;
            hint.textContent = '';
            return;
        }
        const partes = [
            item.escola,
            item.classe,
            item.custo_texto ? `custo ${item.custo_texto}` : '',
            item.pre_requisitos ? `pré-requisitos: ${item.pre_requisitos}` : 'sem pré-requisito',
        ].filter(Boolean);
        hint.hidden = false;
        hint.textContent = `${item.nome}: ${partes.join(' · ')}`;
    }

    function atualizarHintPrereqVant(row, item) {
        if (!row) return;
        let hint = row.querySelector('.fg-prereq-hint');
        const resumo = item && item.pre_requisitos_resumo
            ? String(item.pre_requisitos_resumo).trim()
            : '';
        if (!resumo) {
            hint?.remove();
            return;
        }
        if (!hint) {
            hint = document.createElement('p');
            hint.className = 'fg-prereq-hint';
            row.appendChild(hint);
        }
        hint.textContent = `Pré-requisito: ${resumo}`;
    }

    function applyCatalogCostToInput(custoInp, item) {
        if (!custoInp || !item) return;
        if (item.custo != null && item.custo !== '') {
            custoInp.value = String(item.custo);
            return;
        }
        if (item.custo_texto) {
            const m = String(item.custo_texto).match(/-?\d+/);
            if (m) custoInp.value = m[0];
        }
    }

    // ------------------------------------------------------------------
    // Contrato de custo enriquecido do catálogo (cost_model)
    // Ver `.cursor/requisitos/gurps/02-vantagens-desvantagens-gurps.md`
    // ------------------------------------------------------------------

    function pageRefForItem(item) {
        if (!item) return '';
        const p = Array.isArray(item.paginas) ? item.paginas[0] : null;
        return p != null ? ` (p.${p})` : '';
    }

    function fgControleRoot(row, prefix) {
        // prefix = 'vant' | 'desv'
        return row.querySelector(`.fg-${prefix}-controle`);
    }

    function fgCustoInput(row, prefix) {
        return row.querySelector(`.fg-${prefix}-custo`);
    }

    function fgCustoLabel(row) {
        return row.querySelector('.fg-trait-label--custo');
    }

    /**
     * Quando o custo vem de select/nível, esconde o campo CUSTO duplicado
     * (valor continua no input oculto para persistência).
     * mode: 'manual' | 'derivado'
     */
    function setModoCustoUi(row, prefix, mode) {
        const derivado = mode === 'derivado';
        row.classList.toggle('fg-trait-row--custo-derivado', derivado);
        const label = fgCustoLabel(row);
        const custoInp = fgCustoInput(row, prefix);
        if (label) label.hidden = derivado;
        if (custoInp) {
            if (derivado) {
                custoInp.setAttribute('hidden', '');
                custoInp.readOnly = true;
                custoInp.tabIndex = -1;
            } else {
                custoInp.removeAttribute('hidden');
                custoInp.readOnly = false;
                custoInp.removeAttribute('tabindex');
            }
        }
    }

    function formatOpcaoCustoLabel(opcao, item) {
        const c = Number(opcao?.custo);
        const cTxt = Number.isFinite(c) ? String(c) : '';
        if (opcao?.rotulo) return String(opcao.rotulo);
        const ct = String(item?.custo_texto || '');
        if (/\/\s*n[ií]vel/i.test(ct)) return `${cTxt}/nível`;
        return cTxt;
    }

    /**
     * Um único controle de custo por traço, conforme o livro:
     * - opcoes_discretas → select com as opções (Pacifismo, Hierarquia…)
     * - por_nivel → − nível + e pts derivados
     * - faixa / variável / fixo → só o campo CUSTO (sem caixa extra no meio)
     */
    function renderControleCusto(row, prefix, item) {
        const slot = fgControleRoot(row, prefix);
        const custoInp = fgCustoInput(row, prefix);
        if (!slot || !custoInp) return;
        slot.innerHTML = '';
        slot.hidden = true;
        slot.classList.remove('fg-cost-controle--opcoes');
        row.dataset.costModel = item ? String(item.cost_model || '') : '';
        setModoCustoUi(row, prefix, 'manual');
        if (!item) return;

        const modelo = item.cost_model || 'fixo';

        if (modelo === 'por_nivel' || modelo === 'fixo_mais_por_nivel') {
            const passo = Number(item.custo_por_nivel || item.custo || 0);
            const base = Number(item.custo_base || 0);
            const unidade = item.unidade_nivel || 'nível';
            const nivelInicial = Math.max(1, Number(row.dataset.nivel || 1));
            setModoCustoUi(row, prefix, 'derivado');
            slot.hidden = false;
            slot.innerHTML =
                `<button type="button" class="fg-cost-step" data-dir="-1" aria-label="Diminuir ${unidade}" title="${unidade}">−</button>` +
                `<input type="number" class="fg-cost-nivel" value="${nivelInicial}" min="1" inputmode="numeric" aria-label="${unidade}" title="${unidade}" />` +
                `<button type="button" class="fg-cost-step" data-dir="1" aria-label="Aumentar ${unidade}" title="${unidade}">+</button>` +
                `<span class="fg-cost-pts" aria-live="polite"></span>`;
            const nivelInp = slot.querySelector('.fg-cost-nivel');
            const ptsEl = slot.querySelector('.fg-cost-pts');
            const recalc = () => {
                const n = Math.max(1, Number(nivelInp.value || 1));
                nivelInp.value = String(n);
                row.dataset.nivel = String(n);
                const total = base + passo * n;
                custoInp.value = String(total);
                if (ptsEl) ptsEl.textContent = `${total} pts`;
                atualizarResumoPontosListas();
            };
            slot.querySelectorAll('.fg-cost-step').forEach((btn) => {
                btn.addEventListener('click', () => {
                    const dir = Number(btn.dataset.dir || 0);
                    nivelInp.value = String(Math.max(1, Number(nivelInp.value || 1) + dir));
                    recalc();
                });
            });
            nivelInp.addEventListener('input', recalc);
            recalc();
            return;
        }

        if (modelo === 'opcoes_discretas' && Array.isArray(item.opcoes_custo) && item.opcoes_custo.length) {
            setModoCustoUi(row, prefix, 'derivado');
            slot.hidden = false;
            slot.classList.add('fg-cost-controle--opcoes');
            const salvo = row.dataset.opcao || '';
            const opts = item.opcoes_custo
                .map((o, i) => {
                    const c = Number(o.custo);
                    const label = formatOpcaoCustoLabel(o, item);
                    const val = `${i}`;
                    const sel = val === salvo ? ' selected' : '';
                    const tituloCusto = Number.isFinite(c) ? ` (${c} pts)` : '';
                    return `<option value="${val}"${sel} data-custo="${c}" title="${label}${tituloCusto}">${label}</option>`;
                })
                .join('');
            slot.innerHTML =
                `<label class="fg-trait-label fg-trait-label--opcao">Nível</label>` +
                `<select class="fg-cost-opcao" aria-label="Nível / opção">${opts}</select>` +
                `<span class="fg-cost-pts fg-cost-pts--opcao" aria-live="polite"></span>`;
            const sel = slot.querySelector('.fg-cost-opcao');
            const ptsEl = slot.querySelector('.fg-cost-pts--opcao');
            const apply = () => {
                const opt = sel.selectedOptions[0];
                if (!opt) return;
                row.dataset.opcao = String(sel.selectedIndex);
                const c = Number(opt.dataset.custo);
                custoInp.value = String(c);
                if (ptsEl) ptsEl.textContent = Number.isFinite(c) ? `${c} pts` : '';
                sel.title = `${opt.textContent}${Number.isFinite(c) ? ` — ${c} pts` : ''}`;
                atualizarResumoPontosListas();
            };
            sel.addEventListener('change', apply);
            apply();
            return;
        }

        if (modelo === 'faixa' && item.custo_min != null && item.custo_max != null) {
            const min = Number(item.custo_min);
            const max = Number(item.custo_max);
            const lo = Math.min(min, max);
            const hi = Math.max(min, max);
            custoInp.min = String(lo);
            custoInp.max = String(hi);
            custoInp.title = `Custo entre ${lo} e ${hi}${pageRefForItem(item)}`;
            custoInp.placeholder = `${lo}…${hi}`;
            if (!custoInp.value || Number(custoInp.value) === 0) custoInp.value = String(min);
            // Sem caixa extra no meio — só o campo CUSTO com a faixa.
            return;
        }

        if (modelo === 'variavel') {
            const txt = item.custo_texto || 'Variável';
            custoInp.title = `Custo variável${pageRefForItem(item)}: ${txt}`;
            custoInp.placeholder = txt;
            return;
        }

        // fixo (inclui autocontrole*): só o campo CUSTO, sem caixa intermediária.
        if (item.autocontrole) {
            custoInp.title = `Autocontrole padrão 12 (custo do livro)${pageRefForItem(item)}`;
        }
        if (item.custo_texto) {
            custoInp.placeholder = String(item.custo_texto);
        }
    }

    /**
     * Reidrata o controle de custo (nível / opção) de uma linha usando o valor
     * já salvo em `.fg-{prefix}-custo`. Infere o nível a partir do custo salvo
     * e da regra do catálogo — necessário para reabrir fichas antigas sem regredir.
     */
    function aplicarControleCustoSalvo(row, prefix, saved) {
        const cat = window.__gurpsLiteCatalogo;
        const lista = cat && (prefix === 'vant' ? cat.vantagens : cat.desvantagens);
        if (!lista) return;
        const item = findCatalogItemSmart(lista, (saved && saved.nome) || '');
        if (!item) return;
        const custoSalvo = Number(saved?.custo);

        if (item.cost_model === 'por_nivel' && item.custo_por_nivel) {
            const nivel = Math.max(1, Math.round(custoSalvo / Number(item.custo_por_nivel)));
            row.dataset.nivel = String(Number.isFinite(nivel) && nivel > 0 ? nivel : 1);
        } else if (item.cost_model === 'fixo_mais_por_nivel' && item.custo_por_nivel) {
            const base = Number(item.custo_base || 0);
            const nivel = Math.max(1, Math.round((custoSalvo - base) / Number(item.custo_por_nivel)));
            row.dataset.nivel = String(Number.isFinite(nivel) && nivel > 0 ? nivel : 1);
        } else if (item.cost_model === 'opcoes_discretas' && Array.isArray(item.opcoes_custo)) {
            const idx = item.opcoes_custo.findIndex((o) => Number(o.custo) === custoSalvo);
            if (idx >= 0) row.dataset.opcao = String(idx);
        }

        renderControleCusto(row, prefix, item);
        if (prefix === 'vant') atualizarHintPrereqVant(row, item);
        // Preserva o custo salvo (renderControleCusto pode ter recalculado).
        const custoInp = fgCustoInput(row, prefix);
        if (custoInp && Number.isFinite(custoSalvo)) custoInp.value = String(custoSalvo);
        // Re-sincroniza select/nível com o valor preservado.
        if (item.cost_model === 'opcoes_discretas') {
            const sel = row.querySelector('.fg-cost-opcao');
            if (sel && row.dataset.opcao != null) {
                sel.selectedIndex = Number(row.dataset.opcao);
            }
        }
        if (item.cost_model === 'por_nivel' || item.cost_model === 'fixo_mais_por_nivel') {
            const ptsEl = row.querySelector('.fg-cost-pts');
            if (ptsEl && Number.isFinite(custoSalvo)) ptsEl.textContent = `${custoSalvo} pts`;
        }
    }

    function limparControleCusto(row, prefix) {
        const slot = fgControleRoot(row, prefix);
        if (slot) {
            slot.innerHTML = '';
            slot.hidden = true;
        }
        row.dataset.costModel = '';
        row.dataset.nivel = '';
        row.dataset.opcao = '';
        setModoCustoUi(row, prefix, 'manual');
        const custoInp = fgCustoInput(row, prefix);
        if (custoInp) {
            custoInp.removeAttribute('min');
            custoInp.removeAttribute('max');
            custoInp.removeAttribute('title');
            custoInp.placeholder = '';
        }
    }

    function normText(v) {
        return String(v || '')
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '')
            .trim()
            .toLowerCase();
    }

    /** Mesma regra de `normText`, sem `trim` — para mapear caractere a caractere. */
    function normCharFold(c) {
        return String(c || '')
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '')
            .toLowerCase();
    }

    /**
     * Monta string normalizada (acentos removidos) e mapa índice na normalizada → índice na string original.
     * Ex.: "ação" + query "acao" → match cobre índices originais 0..3.
     */
    function buildNormIndexMap(original) {
        const s = String(original || '');
        let norm = '';
        const normToOrigStart = [];
        for (let i = 0; i < s.length; i += 1) {
            const part = normCharFold(s[i]);
            for (let j = 0; j < part.length; j += 1) {
                normToOrigStart.push(i);
                norm += part[j];
            }
        }
        return { norm, normToOrigStart };
    }

    function findCatalogItemSmart(list, typedName) {
        if (!Array.isArray(list) || !typedName) return null;
        const q = normText(typedName);
        if (!q) return null;
        const exact = list.find((x) => normText(x?.nome) === q);
        if (exact) return exact;
        const starts = list.filter((x) => normText(x?.nome).startsWith(q));
        if (starts.length === 1) return starts[0];
        return null;
    }

    const autoState = {
        root: null,
        input: null,
        items: [],
        active: -1,
    };

    function ensureAutocompleteRoot() {
        if (autoState.root) return autoState.root;
        const root = document.createElement('div');
        root.className = 'fg-autocomplete';
        root.hidden = true;
        document.body.appendChild(root);
        autoState.root = root;
        return root;
    }

    function hideAutocomplete() {
        const root = ensureAutocompleteRoot();
        root.hidden = true;
        root.innerHTML = '';
        autoState.input = null;
        autoState.items = [];
        autoState.active = -1;
    }

    function getAutocompleteSource(input) {
        const cat = window.__gurpsLiteCatalogo;
        if (!cat || !input) return [];
        if (input.classList.contains('fg-per-nome')) return cat.pericias || [];
        if (input.classList.contains('fg-vant-nome')) return cat.vantagens || [];
        if (input.classList.contains('fg-desv-nome')) return cat.desvantagens || [];
        return [];
    }

    function getAutocompleteMatches(input) {
        const q = normText(input?.value);
        if (!q) return [];
        const src = getAutocompleteSource(input);
        return src
            .map((it) => ({ item: it, key: normText(it?.nome) }))
            .filter((x) => x.key.includes(q))
            .sort((a, b) => {
                const ap = xStarts(a.key, q) ? 0 : 1;
                const bp = xStarts(b.key, q) ? 0 : 1;
                if (ap !== bp) return ap - bp;
                return a.item.nome.localeCompare(b.item.nome, 'pt-BR');
            })
            .slice(0, 8)
            .map((x) => x.item);
    }

    function xStarts(x, q) {
        return String(x || '').startsWith(String(q || ''));
    }

    function positionAutocomplete(input) {
        const root = ensureAutocompleteRoot();
        const rect = input.getBoundingClientRect();
        root.style.left = `${window.scrollX + rect.left}px`;
        root.style.top = `${window.scrollY + rect.bottom + 2}px`;
        root.style.width = `${rect.width}px`;
    }

    function renderAutocomplete(input, items) {
        const root = ensureAutocompleteRoot();
        autoState.input = input;
        autoState.items = items;
        autoState.active = -1;
        if (!items.length) {
            hideAutocomplete();
            return;
        }
        const metaLine = (it) => {
            if (input.classList.contains('fg-per-nome')) {
                return `Tipo ${tipoFromCatalogSkill(it)}`;
            }
            const custoLabel = it?.custo_texto || (it?.custo != null ? String(it.custo) : '—');
            return `Custo ${custoLabel}`;
        };
        const escHtml = (s) => String(s || '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
        const hiName = (name) => {
            const nameStr = String(name || '');
            const q = normText(input?.value);
            if (!q) return escHtml(nameStr);
            const { norm, normToOrigStart } = buildNormIndexMap(nameStr);
            const nIdx = norm.indexOf(q);
            if (nIdx < 0) return escHtml(nameStr);
            const lastNorm = nIdx + q.length - 1;
            if (lastNorm >= normToOrigStart.length) return escHtml(nameStr);
            const origStart = normToOrigStart[nIdx];
            const origEnd = normToOrigStart[lastNorm] + 1;
            const a = nameStr.slice(0, origStart);
            const b = nameStr.slice(origStart, origEnd);
            const c = nameStr.slice(origEnd);
            return `${escHtml(a)}<mark>${escHtml(b)}</mark>${escHtml(c)}`;
        };
        root.innerHTML = items
            .map((it, i) => (
                `<button type="button" class="fg-autocomplete-item" data-idx="${i}">` +
                `<span class="fg-autocomplete-main">${hiName(it.nome)}</span>` +
                `<span class="fg-autocomplete-meta">${metaLine(it)}</span>` +
                `</button>`
            ))
            .join('');
        positionAutocomplete(input);
        root.hidden = false;
    }

    function applyAutocompleteSelection(input, itemName) {
        if (!input || !itemName) return;
        input.value = itemName;
        input.dispatchEvent(new Event('input', { bubbles: true }));
        input.dispatchEvent(new Event('change', { bubbles: true }));
        hideAutocomplete();
    }

    function moveAutocompleteActive(delta) {
        if (!autoState.items.length || !autoState.root || autoState.root.hidden) return;
        autoState.active += delta;
        if (autoState.active < 0) autoState.active = autoState.items.length - 1;
        if (autoState.active >= autoState.items.length) autoState.active = 0;
        autoState.root.querySelectorAll('.fg-autocomplete-item').forEach((btn, i) => {
            btn.classList.toggle('is-active', i === autoState.active);
        });
    }

    function wireCatalogRowVant(row) {
        const nome = row.querySelector('.fg-vant-nome');
        if (!nome || nome.dataset.gurpsCatBound) return;
        nome.dataset.gurpsCatBound = '1';
        nome.setAttribute('list', 'dlGurpsLiteVantagens');
        const fillCost = () => {
            const cat = window.__gurpsLiteCatalogo;
            if (!cat?.vantagens) return;
            const n = nome.value.trim();
            const item = findCatalogItemSmart(cat.vantagens, n);
            if (!item) {
                limparControleCusto(row, 'vant');
                atualizarHintPrereqVant(row, null);
                return;
            }
            const custoInp = row.querySelector('.fg-vant-custo');
            applyCatalogCostToInput(custoInp, item);
            renderControleCusto(row, 'vant', item);
            atualizarHintPrereqVant(row, item);
            atualizarResumoPontosListas();
        };
        nome.addEventListener('change', fillCost);
        nome.addEventListener('blur', fillCost);
        nome.addEventListener('input', fillCost);
        row.querySelector('.fg-vant-custo')?.addEventListener('input', atualizarResumoPontosListas);
    }

    function wireCatalogRowDesv(row) {
        const nome = row.querySelector('.fg-desv-nome');
        if (!nome || nome.dataset.gurpsCatBound) return;
        nome.dataset.gurpsCatBound = '1';
        nome.setAttribute('list', 'dlGurpsLiteDesvantagens');
        const fillCost = () => {
            const cat = window.__gurpsLiteCatalogo;
            if (!cat?.desvantagens) return;
            const n = nome.value.trim();
            const item = findCatalogItemSmart(cat.desvantagens, n);
            if (!item) {
                limparControleCusto(row, 'desv');
                return;
            }
            const custoInp = row.querySelector('.fg-desv-custo');
            applyCatalogCostToInput(custoInp, item);
            renderControleCusto(row, 'desv', item);
            atualizarResumoPontosListas();
        };
        nome.addEventListener('change', fillCost);
        nome.addEventListener('blur', fillCost);
        nome.addEventListener('input', fillCost);
        row.querySelector('.fg-desv-custo')?.addEventListener('input', atualizarResumoPontosListas);
    }

    function wireCatalogRowPer(row) {
        const nome = row.querySelector('.fg-per-nome');
        if (!nome || nome.dataset.gurpsCatBound) return;
        nome.dataset.gurpsCatBound = '1';
        nome.setAttribute('list', 'dlGurpsLitePericias');
        const fillType = () => {
            const cat = window.__gurpsLiteCatalogo;
            if (!cat?.pericias) return;
            const n = nome.value.trim();
            const item = findCatalogItemSmart(cat.pericias, n);
            if (!item) return;
            const tipoInp = row.querySelector('.fg-per-tipo');
            if (tipoInp) tipoInp.value = tipoFromCatalogSkill(item);
            recalcularCustoLinhaPericia(row);
            atualizarResumoPontosListas();
        };
        nome.addEventListener('change', fillType);
        nome.addEventListener('blur', fillType);
        nome.addEventListener('input', fillType);
        row.querySelector('.fg-per-tipo')?.addEventListener('input', () => {
            recalcularCustoLinhaPericia(row);
            atualizarResumoPontosListas();
        });
        row.querySelector('.fg-per-nh')?.addEventListener('input', () => {
            recalcularCustoLinhaPericia(row);
            atualizarResumoPontosListas();
            atualizarDefesasEquipamento();
        });
        nome.addEventListener('change', atualizarDefesasEquipamento);
    }

    function rewireAllCatalogRows() {
        document.querySelectorAll('.fg-row-vant').forEach(wireCatalogRowVant);
        document.querySelectorAll('.fg-row-desv').forEach(wireCatalogRowDesv);
        document.querySelectorAll('.fg-row-per').forEach(wireCatalogRowPer);
    }

    function syncXpMirror() {
        const v = el('#fg_pt_total')?.value ?? '0';
        const m = el('#fg_xp_top_mirror');
        if (m) m.textContent = v;
        atualizarChipsFicha();
    }

    function rotuloTipoFicha(tipo) {
        const mapa = { jogador: 'Jogador', monstro: 'Monstro', npc: 'NPC' };
        return mapa[String(tipo || '').toLowerCase()] || 'Jogador';
    }

    function atualizarChipsFicha() {
        const tipo = el('#fg_chip_tipo');
        const conceito = el('#fg_chip_conceito');
        const campanha = el('#fg_chip_campanha');
        const modulos = el('#fg_chip_modulos');
        const pontos = el('#fg_chip_pontos');
        if (tipo) tipo.textContent = rotuloTipoFicha(str('#fg_tipo'));
        if (conceito) conceito.textContent = str('#fg_conceito') || '—';
        if (campanha) {
            const sel = el('#fg_campanha');
            const opt = sel?.selectedOptions?.[0];
            const texto = String(opt?.textContent || '').trim();
            campanha.textContent = sel?.value && texto ? texto : '—';
        }
        if (modulos) modulos.textContent = el('#fg_modulos_ativos')?.textContent || 'Só a ficha básica';
        if (pontos) pontos.textContent = el('#fg_pt_total')?.value ?? '0';
    }

    function atualizarResumoPontosListas() {
        const soma = (selector) => Array.from(document.querySelectorAll(selector))
            .reduce((acc, inp) => {
                const n = Number(inp.value || 0);
                return acc + (Number.isFinite(n) ? n : 0);
            }, 0);
        const per = soma('.fg-per-custo');
        const vant = soma('.fg-vant-custo');
        const desv = soma('.fg-desv-custo');
        const magiaLigada = !window.GurpsFichaModulos || window.GurpsFichaModulos.estaAtivo('magia');
        const mag = magiaLigada ? soma('.fg-mag-custo') : 0;
        const supersLigada = window.GurpsFichaModulos && window.GurpsFichaModulos.estaAtivo('supers');
        const supers = supersLigada ? soma('.fg-supers-custo') : 0;
        const raca = moduloFantasyAtivo() ? Number(window.__gurpsRacaCusto || 0) || 0 : 0;
        const setValNum = (sel, value) => {
            const inp = el(sel);
            if (inp) inp.value = String(Math.trunc(value));
        };
        setValNum('#fg_pt_per', per);
        setValNum('#fg_pt_vant', vant);
        setValNum('#fg_pt_desv', desv);
        setValNum('#fg_pt_magias', mag);
        const totalInp = el('#fg_pt_total');
        if (totalInp) {
            const attr = Number(el('#fg_pt_attr')?.value || 0) || 0;
            totalInp.value = String(Math.trunc(attr + per + vant + desv + mag + raca + supers));
        }
        syncXpMirror();
    }

    function buildExtrasPayload() {
        const enc = {};
        document.querySelectorAll('.ficha-local-enc').forEach((inp) => {
            const k = inp.getAttribute('data-enc');
            if (!enc[k]) enc[k] = {};
            enc[k].fp = inp.value;
        });
        document.querySelectorAll('.ficha-local-enc-d').forEach((inp) => {
            const k = inp.getAttribute('data-enc');
            if (!enc[k]) enc[k] = {};
            enc[k].d = inp.value;
        });
        const hit = {};
        document.querySelectorAll('.ficha-local-hit').forEach((inp) => {
            const p = inp.getAttribute('data-part');
            if (p) hit[p] = inp.value;
        });
        const armaduras = coletarArmaduras();
        const escudos = coletarEscudos();
        const armas = coletarArmas();
        const outros = coletarOutros();
        const armadura = itemEmUso(armaduras);
        const escudoItem = itemEmUso(escudos);
        const armaLinha = itemEmUso(armas);
        const armaItem = armaLinha
            ? itemCatalogoEquip('armas', armaLinha.slug) || armaLinha
            : null;
        const rdArmadura = armadura ? Number(armadura.rd || 0) : 0;
        const rdRaca = rdRacialAtual();
        const rdNatural = Number(window.__gurpsRdNatural || 0) || 0;
        const rd = rdNatural + rdArmadura + rdRaca;
        return {
            criacao: str('#fg_criacao'),
            aparencia_long: el('#fg_aparencia_long')?.value || '',
            status: str('#fg_status'),
            reputacao: str('#fg_reputacao'),
            equipamento: textoEquipamentoLegado(outros),
            outros_itens: outros,
            escudo: escudoItem && escudoItem.bd != null ? `+${escudoItem.bd}` : str('#fg_escudo'),
            ambientacao: str('#fg_ambientacao') || 'generico',
            modulos: window.GurpsFichaModulos ? window.GurpsFichaModulos.listar() : [],
            raca: str('#fg_raca') || 'humano',
            raca_custo: Number(window.__gurpsRacaCusto || 0) || 0,
            raca_aplicada: window.__gurpsRacaAplicada || '',
            template_fantasy: str('#fg_template'),
            rd,
            rd_natural: rdNatural,
            rd_raca: rdRaca,
            armadura_rd: rdArmadura,
            bestiario_slug: window.__gurpsBestiarioSlug || '',
            fantasy_criatura_slug: window.__gurpsFantasyCriaturaSlug || '',
            bestiario_fonte: window.__gurpsBestiarioFonte || '',
            pagina: window.__gurpsBestiarioPagina ?? null,
            ataques: Array.isArray(window.__gurpsBestiarioAtaques)
                ? window.__gurpsBestiarioAtaques
                : [],
            armaduras,
            escudos,
            armas,
            ...(window.GurpsFichaCompanheiros
                ? window.GurpsFichaCompanheiros.coletar()
                : { montarias_familiares: [], veiculos: [] }),
            armadura: armadura
                ? { slug: armadura.slug, nome: armadura.nome, rd: armadura.rd }
                : null,
            escudo_item: escudoItem
                ? { slug: escudoItem.slug, nome: escudoItem.nome, bd: escudoItem.bd }
                : null,
            arma_item: armaItem
                ? { slug: armaItem.slug, nome: armaItem.nome, dano: armaItem.dano }
                : null,
            magias: coletarMagias(),
            supers: {
                origem: str('#fg_supers_origem'),
                vantagens: coletarSupers(),
            },
            enc,
            hit,
            arma: armaLinha
                ? {
                    golp: armaLinha.golp || '',
                    bal: armaLinha.bal || '',
                    nh: armaLinha.nh || '',
                    prec: armaLinha.prec || '',
                    alcance: armaLinha.alcance || '',
                    cdt: armaLinha.cdt || '',
                    tiros: armaLinha.tiros || '',
                }
                : null,
            mt: str('#fg_mt'),
            nt: str('#fg_nt'),
            sequencia: str('#fg_sequencia'),
            xp_gastar: str('#fg_xp_gastar'),
            pf_turno: str('#fg_pf_turno'),
            st_levantar: str('#fg_st_levantar'),
            velocidade_alcance: str('#fg_vel_alcance'),
        };
    }

    function salvarLocal() {
        try {
            localStorage.setItem(localKey(), JSON.stringify(buildExtrasPayload()));
        } catch (e) {
            console.warn('localStorage ficha', e);
        }
    }

    function applyExtrasPayload(o) {
        if (!o || typeof o !== 'object') return;
        if (o.criacao != null) setVal('#fg_criacao', o.criacao);
        if (o.aparencia_long != null && el('#fg_aparencia_long')) {
            el('#fg_aparencia_long').value = o.aparencia_long;
        }
        if (o.status != null) setVal('#fg_status', o.status);
        if (o.reputacao != null) setVal('#fg_reputacao', o.reputacao);
        if (o.equipamento != null && el('#fg_equipamento')) {
            el('#fg_equipamento').value = o.equipamento;
        }
        if (o.escudo != null) setVal('#fg_escudo', o.escudo);
        if (o.ambientacao) setVal('#fg_ambientacao', o.ambientacao);
        if (o.raca) setVal('#fg_raca', o.raca);
        if (o.raca_custo != null) window.__gurpsRacaCusto = Number(o.raca_custo) || 0;
        if (o.raca_aplicada) window.__gurpsRacaAplicada = String(o.raca_aplicada);
        if (o.template_fantasy) setVal('#fg_template', o.template_fantasy);
        window.__gurpsBestiarioSlug = o.bestiario_slug ? String(o.bestiario_slug) : '';
        window.__gurpsFantasyCriaturaSlug = o.fantasy_criatura_slug
            ? String(o.fantasy_criatura_slug)
            : '';
        window.__gurpsBestiarioFonte = o.bestiario_fonte ? String(o.bestiario_fonte) : '';
        window.__gurpsBestiarioPagina = o.pagina ?? null;
        window.__gurpsBestiarioAtaques = Array.isArray(o.ataques) ? o.ataques : [];
        const rdNat =
            o.rd_natural != null
                ? Number(o.rd_natural)
                : o.bestiario_slug || o.fantasy_criatura_slug
                  ? Number(o.rd || 0)
                  : 0;
        window.__gurpsRdNatural = Number.isFinite(rdNat) ? Math.max(0, rdNat) : 0;
        preencherEquipamentos(o);
        preencherOutros(o);
        window.GurpsFichaCompanheiros?.preencher(o);
        if (Array.isArray(o.magias)) preencherMagias(o.magias);
        if (o.supers && typeof o.supers === 'object') {
            setVal('#fg_supers_origem', o.supers.origem || '');
            preencherSupers(o.supers.vantagens || []);
        }
        window.__gurpsFichaExtrasCarregados = o;
        atualizarHintRaca();
        atualizarRdTotal();
        setVal('#fg_mt', o.mt);
        setVal('#fg_nt', o.nt);
        setVal('#fg_sequencia', o.sequencia);
        setVal('#fg_xp_gastar', o.xp_gastar);
        setVal('#fg_pf_turno', o.pf_turno);
        setVal('#fg_st_levantar', o.st_levantar);
        setVal('#fg_vel_alcance', o.velocidade_alcance);
        atualizarHintVelocidadeAlcance();
        if (o.enc) {
            Object.keys(o.enc).forEach((k) => {
                const row = o.enc[k];
                const a = document.querySelector(`.ficha-local-enc[data-enc="${k}"]`);
                const b = document.querySelector(`.ficha-local-enc-d[data-enc="${k}"]`);
                if (a && row.fp != null) a.value = row.fp;
                if (b && row.d != null) b.value = row.d;
            });
        }
        if (o.hit) {
            const hit = { ...o.hit };
            const mig = [
                ['cabeca', 'cranio'],
                ['tronco', 'torso'],
                ['bracos', 'braco'],
                ['pernas', 'perna'],
                ['extrem', 'mao'],
            ];
            mig.forEach(([antigo, novo]) => {
                if (hit[antigo] != null && hit[antigo] !== '' && (hit[novo] == null || hit[novo] === '')) {
                    hit[novo] = hit[antigo];
                }
            });
            Object.keys(hit).forEach((p) => {
                const inp = document.querySelector(`.ficha-local-hit[data-part="${p}"]`);
                if (inp && hit[p] != null) inp.value = hit[p];
            });
        }
    }

    /** True se nada foi salvo ainda no servidor (migração localStorage → API). */
    function extrasServidorVazio(ex) {
        if (!ex || typeof ex !== 'object') return true;
        /* Já persistido no servidor (versão de formato); não sobrescrever com localStorage. */
        if (Object.prototype.hasOwnProperty.call(ex, 'v')) return false;
        const t = (v) => (v == null ? '' : String(v)).trim();
        if (t(ex.criacao)) return false;
        if (t(ex.aparencia_long)) return false;
        if (t(ex.status)) return false;
        if (t(ex.reputacao)) return false;
        if (t(ex.raca) && t(ex.raca) !== 'humano') return false;
        if (t(ex.equipamento)) return false;
        if (t(ex.escudo)) return false;
        if (ex.arma && (t(ex.arma.golp) || t(ex.arma.bal) || t(ex.arma.nh))) return false;
        if (Array.isArray(ex.armas) && ex.armas.length) return false;
        if (Array.isArray(ex.armaduras) && ex.armaduras.length) return false;
        if (Array.isArray(ex.escudos) && ex.escudos.length) return false;
        if (ex.enc && typeof ex.enc === 'object') {
            const encTem = Object.keys(ex.enc).some((k) => {
                const row = ex.enc[k];
                return row && (t(row.fp) || t(row.d));
            });
            if (encTem) return false;
        }
        if (ex.hit && typeof ex.hit === 'object') {
            const hitTem = Object.keys(ex.hit).some((k) => t(ex.hit[k]));
            if (hitTem) return false;
        }
        return true;
    }

    function carregarLocal() {
        try {
            const raw = localStorage.getItem(localKey());
            if (!raw) return;
            applyExtrasPayload(JSON.parse(raw));
        } catch (e) {
            console.warn('carregarLocal', e);
        }
    }

    function setVal(sel, v) {
        const n = el(sel);
        if (n && v != null && v !== '') n.value = v;
    }

    function coletarLinhas(selector, mapFn) {
        return Array.from(document.querySelectorAll(selector)).map(mapFn).filter(Boolean);
    }

    function montarPayload() {
        const hpA = el('#fg_hp_atual');
        const fpA = el('#fg_fp_atual');
        return {
            tipo: str('#fg_tipo') || 'jogador',
            nome: str('#fg_nome'),
            conceito: str('#fg_conceito') || null,
            reacao: str('#fg_reacao') || null,
            idade: str('#fg_idade') || null,
            campanha_id: null,
            iniciativa: num('#fg_iniciativa', 0),
            st_custo: num('#fg_st_custo'),
            st_valor: num('#fg_st_valor', 10),
            dx_custo: num('#fg_dx_custo'),
            dx_valor: num('#fg_dx_valor', 10),
            iq_custo: num('#fg_iq_custo'),
            iq_valor: num('#fg_iq_valor', 10),
            ht_custo: num('#fg_ht_custo'),
            ht_valor: num('#fg_ht_valor', 10),
            vontade_custo: num('#fg_will_custo'),
            vontade_valor: num('#fg_will_valor', 10),
            percepcao_custo: num('#fg_per_custo'),
            percepcao_valor: num('#fg_per_valor', 10),
            pvs_custo: num('#fg_hp_custo'),
            pvs_valor: num('#fg_hp_valor', 10),
            pvs_atual: hpA && hpA.value !== '' ? num('#fg_hp_atual', num('#fg_hp_valor', 10)) : null,
            fadiga_custo: num('#fg_fp_custo'),
            fadiga_valor: num('#fg_fp_valor', 10),
            fadiga_atual: fpA && fpA.value !== '' ? num('#fg_fp_atual', num('#fg_fp_valor', 10)) : null,
            velocidade_custo: num('#fg_vel_custo'),
            velocidade_valor: dec('#fg_vel_valor', '5.00'),
            deslocamento_custo: num('#fg_mov_custo'),
            deslocamento_valor: num('#fg_mov_valor', 5),
            esquiva: num('#fg_esquiva'),
            aparar: num('#fg_aparar'),
            bloqueio: str('#fg_bloqueio') || null,
            dano_impacto: str('#fg_dano_imp') || null,
            dano_balanco: str('#fg_dano_bal') || null,
            pontos_atributos: num('#fg_pt_attr'),
            pontos_vantagens: num('#fg_pt_vant'),
            pontos_desvantagens: num('#fg_pt_desv'),
            pontos_pericias: num('#fg_pt_per'),
            pontos_total: num('#fg_pt_total'),
            vantagens: coletasVantagens(),
            desvantagens: coletasDesvantagens(),
            pericias: coletasPericias(),
            extras: buildExtrasPayload(),
        };
    }

    function coletasVantagens() {
        return coletarLinhas('.fg-row-vant', (row) => {
            const nome = row.querySelector('.fg-vant-nome')?.value?.trim();
            if (!nome) return null;
            const custo = Number(row.querySelector('.fg-vant-custo')?.value || 0);
            return { nome, custo: Number.isFinite(custo) ? custo : 0 };
        });
    }

    function coletasDesvantagens() {
        return coletarLinhas('.fg-row-desv', (row) => {
            const nome = row.querySelector('.fg-desv-nome')?.value?.trim();
            if (!nome) return null;
            const custo = Number(row.querySelector('.fg-desv-custo')?.value || 0);
            return { nome, custo: Number.isFinite(custo) ? custo : 0 };
        });
    }

    function coletasPericias() {
        return coletarLinhas('.fg-row-per', (row) => {
            const nome = row.querySelector('.fg-per-nome')?.value?.trim();
            if (!nome) return null;
            const tipo = row.querySelector('.fg-per-tipo')?.value?.trim() || 'DX/M';
            const nh = Number(row.querySelector('.fg-per-nh')?.value || 0);
            const custo = Number(row.querySelector('.fg-per-custo')?.value || 0);
            return {
                nome,
                tipo,
                nh: Number.isFinite(nh) ? nh : 0,
                custo: Number.isFinite(custo) ? custo : 0,
            };
        });
    }

    function addRowVant() {
        const w = el('#fg_vant_wrap');
        if (!w) return;
        const d = document.createElement('div');
        d.className = 'ficha-linha fg-row-vant fg-trait-row';
        d.innerHTML =
            '<span class="fg-trait-label fg-trait-label--nome">Nome</span>' +
            '<input class="fg-vant-nome fg-trait-nome" type="text" placeholder="Vantagem…" autocomplete="off" aria-label="Nome da vantagem" />' +
            '<div class="fg-vant-controle fg-cost-controle" hidden></div>' +
            '<span class="fg-trait-label fg-trait-label--custo">Custo</span>' +
            '<input class="fg-vant-custo fg-trait-custo" type="number" value="0" inputmode="numeric" aria-label="Custo em pontos" />' +
            '<button type="button" class="ficha-btn ficha-btn--icon ficha-btn--ghost fg-trait-remove" aria-label="Remover">✕</button>';
        d.querySelector('.fg-trait-remove').addEventListener('click', () => {
            d.remove();
            atualizarResumoPontosListas();
        });
        w.appendChild(d);
        wireCatalogRowVant(d);
        atualizarResumoPontosListas();
    }

    function addRowDesv() {
        const w = el('#fg_desv_wrap');
        if (!w) return;
        const d = document.createElement('div');
        d.className = 'ficha-linha fg-row-desv fg-trait-row';
        d.innerHTML =
            '<span class="fg-trait-label fg-trait-label--nome">Nome</span>' +
            '<input class="fg-desv-nome fg-trait-nome" type="text" placeholder="Desvantagem…" autocomplete="off" aria-label="Nome da desvantagem" />' +
            '<div class="fg-desv-controle fg-cost-controle" hidden></div>' +
            '<span class="fg-trait-label fg-trait-label--custo">Custo</span>' +
            '<input class="fg-desv-custo fg-trait-custo" type="number" value="0" inputmode="numeric" aria-label="Custo em pontos" />' +
            '<button type="button" class="ficha-btn ficha-btn--icon ficha-btn--ghost fg-trait-remove" aria-label="Remover">✕</button>';
        d.querySelector('.fg-trait-remove').addEventListener('click', () => {
            d.remove();
            atualizarResumoPontosListas();
        });
        w.appendChild(d);
        wireCatalogRowDesv(d);
        atualizarResumoPontosListas();
    }

    function addRowPer() {
        const tb = el('#fg_per_wrap');
        if (!tb) return;
        const tr = document.createElement('tr');
        tr.className = 'fg-row-per';
        tr.innerHTML =
            '<td><input class="fg-per-nome" type="text" placeholder="Perícia" /></td>' +
            '<td><input class="fg-per-tipo" type="text" placeholder="DX/M" /></td>' +
            '<td><input class="fg-per-nh" type="number" value="10" /></td>' +
            '<td><input class="fg-per-custo" type="number" value="0" readonly tabindex="-1" /></td>' +
            '<td><button type="button" class="ficha-btn ficha-btn--icon ficha-btn--ghost" aria-label="Remover">✕</button></td>';
        tr.querySelector('button').addEventListener('click', () => {
            tr.remove();
            atualizarResumoPontosListas();
            atualizarDefesasEquipamento();
        });
        tb.appendChild(tr);
        wireCatalogRowPer(tr);
        recalcularCustoLinhaPericia(tr);
        atualizarResumoPontosListas();
    }

    window.fgAddVant = addRowVant;
    window.fgAddDesv = addRowDesv;
    window.fgAddPer = addRowPer;

    function preencher(p) {
        const set = (sel, v) => {
            const n = el(sel);
            if (n && v != null) n.value = v;
        };
        set('#fg_tipo', p.tipo);
        set('#fg_nome', p.nome);
        set('#fg_conceito', p.conceito);
        set('#fg_reacao', p.reacao);
        set('#fg_idade', p.idade);
        set('#fg_iniciativa', p.iniciativa);
        set('#fg_st_custo', p.st_custo);
        set('#fg_st_valor', p.st_valor);
        set('#fg_dx_custo', p.dx_custo);
        set('#fg_dx_valor', p.dx_valor);
        set('#fg_iq_custo', p.iq_custo);
        set('#fg_iq_valor', p.iq_valor);
        set('#fg_ht_custo', p.ht_custo);
        set('#fg_ht_valor', p.ht_valor);
        set('#fg_will_custo', p.vontade_custo);
        set('#fg_will_valor', p.vontade_valor);
        set('#fg_per_custo', p.percepcao_custo);
        set('#fg_per_valor', p.percepcao_valor);
        set('#fg_hp_custo', p.pvs_custo);
        set('#fg_hp_valor', p.pvs_valor);
        set('#fg_hp_atual', p.pvs_atual);
        set('#fg_fp_custo', p.fadiga_custo);
        set('#fg_fp_valor', p.fadiga_valor);
        set('#fg_fp_atual', p.fadiga_atual);
        set('#fg_vel_custo', p.velocidade_custo);
        set('#fg_vel_valor', p.velocidade_valor);
        set('#fg_mov_custo', p.deslocamento_custo);
        set('#fg_mov_valor', p.deslocamento_valor);
        set('#fg_esquiva', p.esquiva);
        set('#fg_aparar', p.aparar);
        set('#fg_bloqueio', p.bloqueio || '');
        set('#fg_dano_imp', p.dano_impacto || '');
        set('#fg_dano_bal', p.dano_balanco || '');
        set('#fg_pt_attr', p.pontos_atributos);
        set('#fg_pt_vant', p.pontos_vantagens);
        set('#fg_pt_desv', p.pontos_desvantagens);
        set('#fg_pt_per', p.pontos_pericias);
        set('#fg_pt_total', p.pontos_total);
        syncXpMirror();

        revokePendingPortrait();
        applyPortraitDisplay(p.foto_url ? resolvePortraitUrl(p.foto_url) : '');

        el('#fg_vant_wrap').innerHTML = '';
        el('#fg_desv_wrap').innerHTML = '';
        el('#fg_per_wrap').innerHTML = '';
        (p.vantagens || []).forEach((v) => {
            addRowVant();
            const rows = document.querySelectorAll('.fg-row-vant');
            const r = rows[rows.length - 1];
            if (r && v) {
                r.querySelector('.fg-vant-nome').value = v.nome;
                r.querySelector('.fg-vant-custo').value = v.custo;
                aplicarControleCustoSalvo(r, 'vant', v);
            }
        });
        (p.desvantagens || []).forEach((v) => {
            addRowDesv();
            const rows = document.querySelectorAll('.fg-row-desv');
            const r = rows[rows.length - 1];
            if (r && v) {
                r.querySelector('.fg-desv-nome').value = v.nome;
                r.querySelector('.fg-desv-custo').value = v.custo;
                aplicarControleCustoSalvo(r, 'desv', v);
            }
        });
        (p.pericias || []).forEach((v) => {
            addRowPer();
            const rows = document.querySelectorAll('.fg-row-per');
            const r = rows[rows.length - 1];
            if (r && v) {
                r.querySelector('.fg-per-nome').value = v.nome;
                r.querySelector('.fg-per-tipo').value = v.tipo;
                r.querySelector('.fg-per-nh').value = v.nh;
                r.querySelector('.fg-per-custo').value = v.custo;
            }
        });
        rewireAllCatalogRows();
        recalcularCustosPericiasVisiveis();
    }

    function preencherJogador(personagem) {
        const u = typeof AuthService !== 'undefined' ? AuthService.getUsuario() : null;
        const inp = el('#fg_jogador_leitura');
        if (!inp) return;
        const dono = String(personagem?.dono_nome || '').trim();
        inp.value = dono || u?.nome || u?.email || '—';
    }

    async function initCampanhaSolicitacao(personagem) {
        if (!window.GurpsFichaCampanhaSolicitacao) return;
        const tipo = String(personagem?.tipo || 'jogador').toLowerCase();
        if (tipo !== 'jogador') return;
        const uid = typeof AuthService !== 'undefined' ? AuthService.getUsuario?.()?.id : null;
        if (!uid || Number(personagem.dono_id) !== Number(uid)) return;
        await window.GurpsFichaCampanhaSolicitacao.init({
            getPersonagemId: () => (id ? Number(id) : null),
            getCampanhaIdVinculada: () => personagem?.campanha_id ?? null,
            Toast,
        });
        if (personagem?.campanha_id && window.GurpsFichaCampanhaSolicitacao.setVinculadoCampanhaId) {
            window.GurpsFichaCampanhaSolicitacao.setVinculadoCampanhaId(personagem.campanha_id);
        }
    }

    async function carregar() {
        updatePortraitHint();
        preencherJogador();
        if (!id) {
            addRowVant();
            addRowDesv();
            addRowPer();
            carregarLocal();
            aplicarDerivadosGurpsLiteFicha();
            const usuario = AuthService.getUsuario?.();
            await initCampanhaSolicitacao({
                tipo: 'jogador',
                dono_id: usuario?.id,
            });
            return;
        }
        try {
            const p = await svc.obter(Number(id));
            preencherJogador(p);
            preencher(p);
            await initCampanhaSolicitacao(p);
            el('#fg_titulo_sub').textContent = p.nome ? ` — ${p.nome}` : '';
            atualizarTituloPersonagem(p.nome);
            const ex = p.extras && typeof p.extras === 'object' ? p.extras : {};
            applyExtrasPayload(ex);
            if (extrasServidorVazio(ex)) {
                carregarLocal();
            } else {
                salvarLocal();
            }
            aplicarDerivadosGurpsLiteFicha();
            atualizarChipsFicha();
        } catch (e) {
            Toast.error(e.message || 'Erro ao carregar');
        }
    }

    async function salvar() {
        const payload = montarPayload();
        if (!payload.nome) {
            Toast.error('Nome do personagem é obrigatório');
            return;
        }
        try {
            if (id) {
                await svc.atualizar(Number(id), payload);
                salvarLocal();
                Toast.success('Ficha atualizada');
            } else {
                const criado = await svc.criar(payload);
                salvarLocal();
                try {
                    const novo = localStorage.getItem(localKey());
                    if (novo) {
                        localStorage.setItem(`gurps_ficha_local_${criado.id}`, novo);
                        localStorage.removeItem('gurps_ficha_local_novo');
                    }
                } catch (e) { /* ignore */ }
                if (pendingPortrait?.file) {
                    try {
                        await svc.enviarFoto(criado.id, pendingPortrait.file);
                    } catch (e) {
                        Toast.error(e.message || 'Personagem criado; envie o retrato novamente pela ficha.');
                    }
                }
                if (pendingPortrait?.previewUrl) {
                    URL.revokeObjectURL(pendingPortrait.previewUrl);
                }
                pendingPortrait = null;
                Toast.success('Personagem criado');
                window.location.href = `ficha-personagem.html?id=${criado.id}`;
                return;
            }
        } catch (e) {
            Toast.error(e.message || 'Erro ao salvar');
        }
    }

    document.addEventListener('DOMContentLoaded', async () => {
        AuthService.configurarHeaderUsuario();
        configurarVoltarFicha();
        window.GurpsFichaCompanheiros?.iniciar({ onChange: salvarLocal });
        await popularDatalistsLite();
        preencherTabelaVelocidadeAlcance();
        await popularCatalogosExtras();
        await carregar();
        if (!str('#fg_st_levantar')) {
            setVal('#fg_st_levantar', String(Math.trunc(num('#fg_st_valor', 10))));
        }
        aplicarAmbientacaoInicial();
        atualizarChipsFicha();
        el('#btnSalvarFicha')?.addEventListener('click', salvar);
        el('#fg_nome')?.addEventListener('input', () => {
            atualizarTituloPersonagem(str('#fg_nome'));
            atualizarChipsFicha();
        });
        ['#fg_tipo', '#fg_conceito', '#fg_campanha'].forEach((sel) => {
            el(sel)?.addEventListener('input', atualizarChipsFicha);
            el(sel)?.addEventListener('change', atualizarChipsFicha);
        });
        el('#fg_vant_add')?.addEventListener('click', addRowVant);
        el('#fg_desv_add')?.addEventListener('click', addRowDesv);
        el('#fg_per_add')?.addEventListener('click', addRowPer);
        el('#fg_pt_total')?.addEventListener('input', syncXpMirror);
        el('#fg_ht_valor')?.addEventListener('input', onHtValorInput);
        el('#fg_dx_valor')?.addEventListener('input', aplicarDerivadosGurpsLiteFicha);
        el('#fg_st_valor')?.addEventListener('input', onStValorInput);
        el('#fg_iq_valor')?.addEventListener('input', aplicarDerivadosGurpsLiteFicha);
        ['#fg_st_valor', '#fg_dx_valor', '#fg_iq_valor', '#fg_ht_valor', '#fg_per_valor', '#fg_will_valor']
            .forEach((sel) => el(sel)?.addEventListener('input', recalcularCustosPericiasVisiveis));
        ['#fg_hp_valor', '#fg_fp_valor', '#fg_will_valor', '#fg_per_valor'].forEach((sel) => {
            el(sel)?.addEventListener('input', aplicarDerivadosGurpsLiteFicha);
        });
        /* btnTrocarJogo / btnLogout: configurarHeaderUsuario() já associa quando há usuário */

        el('#fg_portrait_file')?.addEventListener('change', (ev) => {
            const f = ev.target?.files?.[0];
            ev.target.value = '';
            if (f) onPortraitFileSelected(f);
        });
        const portraitBox = el('#fg_portrait_box');
        const abrirSeletorRetrato = () => el('#fg_portrait_file')?.click();
        portraitBox?.addEventListener('click', abrirSeletorRetrato);
        portraitBox?.addEventListener('keydown', (ev) => {
            if (ev.key === 'Enter' || ev.key === ' ') {
                ev.preventDefault();
                abrirSeletorRetrato();
            }
        });
        el('#fg_portrait_clear')?.addEventListener('click', async () => {
            revokePendingPortrait();
            if (id) {
                try {
                    await svc.atualizar(Number(id), { foto_url: null });
                    applyPortraitDisplay('');
                    Toast.success('Retrato removido');
                } catch (e) {
                    Toast.error(e.message || 'Erro ao remover retrato');
                }
            } else {
                applyPortraitDisplay('');
            }
            updatePortraitHint();
        });

        document.querySelectorAll('.ficha-local-enc, .ficha-local-enc-d, .ficha-local-hit, .ficha-local-arma, #fg_aparencia_long, #fg_equipamento, #fg_escudo, #fg_criacao, #fg_mt, #fg_nt, #fg_sequencia, #fg_xp_gastar, #fg_pf_turno, #fg_st_levantar, #fg_vel_alcance').forEach((elem) => {
            elem.addEventListener('change', salvarLocal);
        });
        el('#fg_vel_alcance')?.addEventListener('change', atualizarHintVelocidadeAlcance);

        document.addEventListener('focusin', (ev) => {
            const inp = ev.target;
            if (!(inp instanceof HTMLInputElement)) return;
            if (!inp.classList.contains('fg-per-nome') && !inp.classList.contains('fg-vant-nome') && !inp.classList.contains('fg-desv-nome')) {
                hideAutocomplete();
                return;
            }
            const matches = getAutocompleteMatches(inp);
            renderAutocomplete(inp, matches);
        });

        document.addEventListener('input', (ev) => {
            const inp = ev.target;
            if (!(inp instanceof HTMLInputElement)) return;
            if (!inp.classList.contains('fg-per-nome') && !inp.classList.contains('fg-vant-nome') && !inp.classList.contains('fg-desv-nome')) return;
            const matches = getAutocompleteMatches(inp);
            renderAutocomplete(inp, matches);
        });

        document.addEventListener('keydown', (ev) => {
            const inp = ev.target;
            if (!(inp instanceof HTMLInputElement)) return;
            if (inp !== autoState.input) return;
            if (autoState.root?.hidden) return;
            if (ev.key === 'ArrowDown') {
                ev.preventDefault();
                moveAutocompleteActive(1);
            } else if (ev.key === 'ArrowUp') {
                ev.preventDefault();
                moveAutocompleteActive(-1);
            } else if (ev.key === 'Enter') {
                if (autoState.active >= 0 && autoState.items[autoState.active]) {
                    ev.preventDefault();
                    applyAutocompleteSelection(inp, autoState.items[autoState.active].nome);
                }
            } else if (ev.key === 'Escape') {
                hideAutocomplete();
            }
        });

        document.addEventListener('mousedown', (ev) => {
            const tgt = ev.target;
            if (!(tgt instanceof HTMLElement)) return;
            if (tgt.closest('.fg-autocomplete')) return;
            if (tgt.classList.contains('fg-per-nome') || tgt.classList.contains('fg-vant-nome') || tgt.classList.contains('fg-desv-nome')) return;
            hideAutocomplete();
        });

        document.addEventListener('click', (ev) => {
            const btn = ev.target instanceof HTMLElement ? ev.target.closest('.fg-autocomplete-item') : null;
            if (!btn || !(btn instanceof HTMLButtonElement)) return;
            const idx = Number(btn.dataset.idx || -1);
            const item = idx >= 0 ? autoState.items[idx] : null;
            if (!item || !autoState.input) return;
            applyAutocompleteSelection(autoState.input, item.nome);
        });

        window.addEventListener('resize', () => {
            if (autoState.input && autoState.root && !autoState.root.hidden) {
                positionAutocomplete(autoState.input);
            }
        });

        window.addEventListener('scroll', () => {
            if (autoState.input && autoState.root && !autoState.root.hidden) {
                positionAutocomplete(autoState.input);
            }
        }, true);

        window.GurpsFichaModulos?.iniciarUi();
        document.addEventListener('gurps-ficha-modulos-change', () => {
            atualizarVisibilidadeRaca();
            atualizarResumoPontosListas();
            atualizarChipsFicha();
            salvarLocal();
        });
        el('#fg_raca')?.addEventListener('change', () => {
            atualizarHintRaca();
            salvarLocal();
        });
        el('#fg_raca_aplicar')?.addEventListener('click', aplicarModsRaca);
        el('#fg_template')?.addEventListener('change', aplicarTemplateFantasy);
        el('#fg_armadura_add')?.addEventListener('click', () => abrirModalEquipamento('armaduras'));
        el('#fg_escudo_add')?.addEventListener('click', () => abrirModalEquipamento('escudos'));
        el('#fg_arma_add')?.addEventListener('click', () => abrirModalEquipamento('armas'));
        el('#fg_outro_add')?.addEventListener('click', () => {
            addItemOutro({ nome: '', qtd: 1, peso_kg: 0 });
            el('#fg_outros_lista .fg-outro-nome')?.focus();
            salvarLocal();
            atualizarCargaFicha();
        });
        el('#fg_equip_modal_fechar')?.addEventListener('click', fecharModalEquipamento);
        el('#fg_equip_modal')?.addEventListener('click', (ev) => {
            if (ev.target === el('#fg_equip_modal')) fecharModalEquipamento();
        });
        el('#fg_equip_modal_busca')?.addEventListener('input', renderizarCatalogoEquipamento);
        el('#fg_equip_aba_catalogo')?.addEventListener('click', () => mostrarAbaEquipamento('catalogo'));
        el('#fg_equip_aba_criar')?.addEventListener('click', () => mostrarAbaEquipamento('criar'));
        el('#fg_criar_alcance_tipo')?.addEventListener('change', atualizarCamposCriarArma);
        el('#fg_equip_form_criar')?.addEventListener('submit', (ev) => {
            ev.preventDefault();
            salvarItemCustomizado();
        });
        document.addEventListener('keydown', (ev) => {
            if (ev.key === 'Escape') fecharModalEquipamento();
        });
        el('#fg_mag_add')?.addEventListener('click', () => addRowMagia());
        el('#fg_supers_add')?.addEventListener('click', () => addRowSupers({ tipo: 'vantagem' }));
        el('#fg_supers_poder_add')?.addEventListener('click', () => addRowSupers({ tipo: 'poder', nivel: 1 }));
        el('#fg_supers_origem')?.addEventListener('input', salvarLocal);
    });

    function itemCatalogoEquip(chave, slug) {
        const cat = window.__gurpsEquipCatalogo;
        if (!cat || !slug) return null;
        return (cat[chave] || []).find((x) => x.slug === slug) || null;
    }

    function armaTemConteudo(arma) {
        if (!arma || typeof arma !== 'object') return false;
        const texto = (v) => String(v == null ? '' : v).trim();
        return Boolean(
            texto(arma.slug) ||
            texto(arma.nome) ||
            texto(arma.golp) ||
            texto(arma.bal) ||
            texto(arma.nh) ||
            texto(arma.prec)
        );
    }

    function itemEmUso(lista) {
        const itens = Array.isArray(lista) ? lista : [];
        return itens.find((item) => item && item.em_uso) || itens[0] || null;
    }

    function listaEquipDoWrap(sel) {
        return Array.from(document.querySelectorAll(`${sel} .ficha-equip-item`));
    }

    function garantirUsoUnico(sel) {
        const rows = listaEquipDoWrap(sel);
        if (!rows.length) return;
        const marcados = rows.filter((row) => row.querySelector('.fg-equip-uso')?.checked);
        if (!marcados.length) {
            const radio = rows[0].querySelector('.fg-equip-uso');
            if (radio) radio.checked = true;
        } else {
            marcados.slice(1).forEach((row) => {
                const radio = row.querySelector('.fg-equip-uso');
                if (radio) radio.checked = false;
            });
        }
        rows.forEach((row) => {
            row.classList.toggle('is-uso', Boolean(row.querySelector('.fg-equip-uso')?.checked));
        });
    }

    function coletarArmaduras() {
        return listaEquipDoWrap('#fg_armaduras_lista').map((row) => ({
            slug: row.dataset.slug || '',
            nome: row.dataset.nome || '',
            rd: Number(row.dataset.rd || 0) || 0,
            peso_kg: Number(row.dataset.peso || 0) || 0,
            custo: row.dataset.custo === '' ? null : Number(row.dataset.custo),
            nt: row.dataset.nt || '',
            local: row.dataset.local || '',
            cl: row.dataset.cl || '',
            observacoes: row.dataset.obs || '',
            custom: row.dataset.custom === '1',
            em_uso: Boolean(row.querySelector('.fg-equip-uso')?.checked),
        })).filter((item) => item.slug || item.nome);
    }

    function coletarEscudos() {
        return listaEquipDoWrap('#fg_escudos_lista').map((row) => ({
            slug: row.dataset.slug || '',
            nome: row.dataset.nome || '',
            bd: Number(row.dataset.bd || 0) || 0,
            rd: Number(row.dataset.rd || 0) || 0,
            peso_kg: Number(row.dataset.peso || 0) || 0,
            custo: row.dataset.custo === '' ? null : Number(row.dataset.custo),
            nt: row.dataset.nt || '',
            cl: row.dataset.cl || '',
            observacoes: row.dataset.obs || '',
            custom: row.dataset.custom === '1',
            em_uso: Boolean(row.querySelector('.fg-equip-uso')?.checked),
        })).filter((item) => item.slug || item.nome);
    }

    function coletarArmas() {
        return listaEquipDoWrap('#fg_armas_lista').map((row) => ({
            slug: row.dataset.slug || '',
            nome: row.dataset.nome || '',
            dano: row.dataset.dano || '',
            alcance_tipo: row.dataset.alcanceTipo || '',
            pericia: row.dataset.pericia || '',
            tipo_dano: row.dataset.tipoDano || '',
            st_min: row.dataset.stMin === '' ? null : Number(row.dataset.stMin),
            peso_kg: Number(row.dataset.peso || 0) || 0,
            custo: row.dataset.custo === '' ? null : Number(row.dataset.custo),
            nt: row.dataset.nt || '',
            aparar: row.dataset.aparar || '',
            observacoes: row.dataset.obs || '',
            custom: row.dataset.custom === '1',
            golp: String(row.querySelector('.fg-arma-golp')?.value || '').trim(),
            bal: String(row.querySelector('.fg-arma-bal')?.value || '').trim(),
            nh: String(row.querySelector('.fg-arma-nh')?.value || '').trim(),
            prec: String(row.querySelector('.fg-arma-prec')?.value || '').trim(),
            alcance: String(row.querySelector('.fg-arma-alcance')?.value || '').trim(),
            alcance_txt: String(row.querySelector('.fg-arma-alcance')?.value || '').trim(),
            cdt: String(row.querySelector('.fg-arma-cdt')?.value || '').trim(),
            tiros: String(row.querySelector('.fg-arma-tiros')?.value || '').trim(),
            em_uso: Boolean(row.querySelector('.fg-equip-uso')?.checked),
        })).filter((item) => item.slug || item.nome);
    }

    function formatarKg(valor) {
        const n = Number(valor);
        if (!Number.isFinite(n)) return '';
        return `${String(n).replace('.', ',')} kg`;
    }

    function formatarCusto(valor) {
        const n = Number(valor);
        if (!Number.isFinite(n)) return '';
        return `$ ${String(n).replace('.', ',')}`;
    }

    function metaEquipamento(tipo, item) {
        const partes = [];
        if (tipo === 'armaduras') partes.push(`RD ${item.rd ?? 0}`);
        if (tipo === 'escudos') partes.push(`BD +${item.bd ?? 0}`);
        if (tipo === 'armas') {
            if (item.dano) partes.push(item.dano);
            if (item.tipo_dano) partes.push(item.tipo_dano);
            if (item.pericia) partes.push(item.pericia);
            if (item.st_min != null && item.st_min !== '') partes.push(`ST ${item.st_min}`);
            if (item.prec != null && item.prec !== '') partes.push(`Prec ${item.prec}`);
        }
        const peso = formatarKg(item.peso_kg);
        const custo = formatarCusto(item.custo);
        if (peso) partes.push(peso);
        if (custo) partes.push(custo);
        return partes.filter(Boolean).join(' · ');
    }

    function addItemArmadura(dados) {
        addItemEquipSimples('#fg_armaduras_lista', 'armaduras', dados, 'fg_armadura_uso');
    }

    function addItemEscudo(dados) {
        addItemEquipSimples('#fg_escudos_lista', 'escudos', dados, 'fg_escudo_uso');
    }

    function addItemEquipSimples(sel, tipo, dados, radioName) {
        const wrap = el(sel);
        if (!wrap || !dados) return;
        const cat = itemCatalogoEquip(tipo, dados.slug) || dados;
        const row = document.createElement('article');
        row.className = 'ficha-equip-item';
        row.dataset.slug = cat.slug || dados.slug || '';
        row.dataset.nome = cat.nome || dados.nome || '';
        if (tipo === 'armaduras') row.dataset.rd = String(cat.rd ?? dados.rd ?? 0);
        if (tipo === 'escudos') {
            row.dataset.bd = String(cat.bd ?? dados.bd ?? 0);
            row.dataset.rd = String(cat.rd ?? dados.rd ?? 0);
        }
        row.dataset.peso = String(cat.peso_kg ?? dados.peso_kg ?? 0);
        row.dataset.custo = String(cat.custo ?? dados.custo ?? '');
        row.dataset.nt = String(cat.nt ?? dados.nt ?? '');
        row.dataset.local = String(dados.local || cat.local || '');
        row.dataset.cl = String(dados.cl || cat.cl || '');
        row.dataset.obs = String(dados.observacoes || cat.observacoes || '');
        row.dataset.custom = dados.custom || String(row.dataset.slug).startsWith('custom_') ? '1' : '';
        const emUso = dados.em_uso || !listaEquipDoWrap(sel).length;
        row.innerHTML =
            '<div class="ficha-equip-item-topo">' +
            `<div><span class="ficha-equip-item-nome">${escapeHtmlEquip(row.dataset.nome || 'Item')}</span>` +
            `<span class="ficha-equip-item-meta">${escapeHtmlEquip(metaEquipamento(tipo, cat))}</span></div>` +
            '<div class="ficha-equip-item-acoes">' +
            `<label class="ficha-equip-uso"><input class="fg-equip-uso" type="radio" name="${radioName}" ${emUso ? 'checked' : ''} /> Em uso</label>` +
            '<button type="button" class="ficha-btn ficha-btn--icon ficha-btn--ghost" aria-label="Remover">✕</button>' +
            '</div></div>';
        const aposMudanca = () => {
            garantirUsoUnico(sel);
            if (tipo === 'armaduras') atualizarRdTotal();
            if (tipo === 'escudos') aplicarEscudoEmUso();
            atualizarCargaFicha();
            atualizarDefesasEquipamento();
            salvarLocal();
        };
        row.querySelector('.fg-equip-uso')?.addEventListener('change', aposMudanca);
        row.querySelector('button')?.addEventListener('click', () => {
            row.remove();
            aposMudanca();
        });
        wrap.appendChild(row);
        garantirUsoUnico(sel);
        if (tipo === 'armaduras') atualizarRdTotal();
        if (tipo === 'escudos') aplicarEscudoEmUso();
        atualizarCargaFicha();
        atualizarDefesasEquipamento();
    }

    function addItemArma(dados) {
        const wrap = el('#fg_armas_lista');
        if (!wrap || !dados) return;
        const cat = itemCatalogoEquip('armas', dados.slug) || dados;
        const stats = {
            ...statsArmaDoCatalogo(cat),
            golp: dados.golp || '',
            bal: dados.bal || '',
            nh: dados.nh || '',
            prec: dados.prec || '',
            alcance: alcanceTextoArma(dados, cat),
            cdt: dados.cdt || '',
            tiros: dados.tiros || '',
        };
        if (!stats.golp && !stats.bal && !stats.nh) {
            Object.assign(stats, statsArmaDoCatalogo(cat));
        } else {
            const base = statsArmaDoCatalogo(cat);
            stats.golp = stats.golp || base.golp;
            stats.bal = stats.bal || base.bal;
            stats.nh = stats.nh || base.nh;
            stats.prec = stats.prec || base.prec;
            stats.alcance = stats.alcance || base.alcance;
            stats.cdt = stats.cdt || base.cdt;
            stats.tiros = stats.tiros || base.tiros;
        }
        const ranged = String(cat.alcance || dados.alcance_tipo || '') === 'distancia' || Boolean(stats.prec);
        const emUso = dados.em_uso || !listaEquipDoWrap('#fg_armas_lista').length;
        const row = document.createElement('article');
        row.className = 'ficha-equip-item';
        row.dataset.slug = cat.slug || dados.slug || '';
        row.dataset.nome = cat.nome || dados.nome || '';
        row.dataset.dano = cat.dano || dados.dano || '';
        row.dataset.alcanceTipo = cat.alcance || dados.alcance_tipo || '';
        row.dataset.pericia = cat.pericia || dados.pericia || '';
        row.dataset.tipoDano = cat.tipo_dano || dados.tipo_dano || '';
        row.dataset.stMin = cat.st_min == null && dados.st_min == null ? '' : String(cat.st_min ?? dados.st_min);
        row.dataset.peso = String(cat.peso_kg ?? dados.peso_kg ?? 0);
        row.dataset.custo = String(cat.custo ?? dados.custo ?? '');
        row.dataset.nt = String(cat.nt ?? dados.nt ?? '');
        row.dataset.aparar = String(dados.aparar || cat.aparar || '');
        row.dataset.obs = String(dados.observacoes || cat.observacoes || '');
        row.dataset.custom = dados.custom || String(row.dataset.slug).startsWith('custom_') ? '1' : '';
        row.innerHTML =
            '<div class="ficha-equip-item-topo">' +
            `<div><span class="ficha-equip-item-nome">${escapeHtmlEquip(row.dataset.nome || 'Arma')}</span>` +
            `<span class="ficha-equip-item-meta">${escapeHtmlEquip(metaEquipamento('armas', { ...cat, prec: stats.prec }))}</span></div>` +
            '<div class="ficha-equip-item-acoes">' +
            `<label class="ficha-equip-uso"><input class="fg-equip-uso" type="radio" name="fg_arma_uso" ${emUso ? 'checked' : ''} /> Em uso</label>` +
            '<button type="button" class="ficha-btn ficha-btn--icon ficha-btn--ghost" aria-label="Remover">✕</button>' +
            '</div></div>' +
            '<div class="ficha-weapons-row">' +
            `<div><label>Golpe</label><input type="text" class="ficha-local-arma fg-arma-golp" value="${escapeAttrEquip(stats.golp)}" /></div>` +
            `<div><label>Balanço</label><input type="text" class="ficha-local-arma fg-arma-bal" value="${escapeAttrEquip(stats.bal)}" /></div>` +
            `<div><label>NH</label><input type="text" class="ficha-local-arma fg-arma-nh" value="${escapeAttrEquip(stats.nh)}" /></div>` +
            '</div>' +
            `<div class="ficha-weapons-row ficha-weapons-row--ranged"${ranged ? '' : ' hidden'}>` +
            `<div><label>Prec</label><input type="text" class="ficha-local-arma fg-arma-prec" value="${escapeAttrEquip(stats.prec)}" /></div>` +
            `<div><label>Alcance</label><input type="text" class="ficha-local-arma fg-arma-alcance" value="${escapeAttrEquip(stats.alcance)}" /></div>` +
            `<div><label>CdT</label><input type="text" class="ficha-local-arma fg-arma-cdt" value="${escapeAttrEquip(stats.cdt)}" /></div>` +
            `<div><label>Tiros</label><input type="text" class="ficha-local-arma fg-arma-tiros" value="${escapeAttrEquip(stats.tiros)}" /></div>` +
            '</div>';
        const aposMudanca = () => {
            garantirUsoUnico('#fg_armas_lista');
            atualizarCargaFicha();
            atualizarDefesasEquipamento();
            salvarLocal();
        };
        row.querySelector('.fg-equip-uso')?.addEventListener('change', aposMudanca);
        row.querySelector('button')?.addEventListener('click', () => {
            row.remove();
            aposMudanca();
        });
        row.querySelectorAll('input.ficha-local-arma').forEach((inp) => {
            inp.addEventListener('change', aposMudanca);
        });
        wrap.appendChild(row);
        garantirUsoUnico('#fg_armas_lista');
        atualizarCargaFicha();
        atualizarDefesasEquipamento();
    }

    function escapeHtmlEquip(valor) {
        return String(valor || '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function escapeAttrEquip(valor) {
        return escapeHtmlEquip(valor).replace(/'/g, '&#39;');
    }

    function aplicarEscudoEmUso() {
        const escudo = itemEmUso(coletarEscudos());
        if (escudo && escudo.bd != null) setVal('#fg_escudo', `+${escudo.bd}`);
        else if (!coletarEscudos().length) setVal('#fg_escudo', '');
    }

    function coletarOutros() {
        return listaEquipDoWrap('#fg_outros_lista').map((row) => ({
            nome: String(row.querySelector('.fg-outro-nome')?.value || '').trim(),
            qtd: Math.max(1, Math.trunc(Number(row.querySelector('.fg-outro-qtd')?.value || 1) || 1)),
            peso_kg: Number(row.querySelector('.fg-outro-peso')?.value || 0) || 0,
        })).filter((item) => item.nome);
    }

    function textoEquipamentoLegado(outros) {
        const lista = Array.isArray(outros) ? outros : coletarOutros();
        return lista
            .map((item) => `${item.nome}${item.qtd > 1 ? ` ×${item.qtd}` : ''}`)
            .join(', ');
    }

    function addItemOutro(dados) {
        const wrap = el('#fg_outros_lista');
        if (!wrap) return;
        const row = document.createElement('article');
        row.className = 'ficha-equip-item';
        const nome = dados?.nome || '';
        const qtd = Math.max(1, Math.trunc(Number(dados?.qtd || 1) || 1));
        const peso = Number(dados?.peso_kg || 0) || 0;
        row.innerHTML =
            '<div class="ficha-equip-outro-grid">' +
            `<label>Nome<input class="fg-outro-nome" type="text" value="${escapeAttrEquip(nome)}" placeholder="Mochila" /></label>` +
            `<label>Qtd<input class="fg-outro-qtd" type="number" min="1" value="${qtd}" /></label>` +
            `<label>Peso kg<input class="fg-outro-peso" type="number" min="0" step="0.01" value="${peso}" /></label>` +
            '<button type="button" class="ficha-btn ficha-btn--icon ficha-btn--ghost" aria-label="Remover">✕</button>' +
            '</div>';
        const apos = () => {
            atualizarCargaFicha();
            salvarLocal();
        };
        row.querySelectorAll('input').forEach((inp) => inp.addEventListener('change', apos));
        row.querySelector('button')?.addEventListener('click', () => {
            row.remove();
            apos();
        });
        wrap.appendChild(row);
    }

    function preencherOutros(o) {
        const wrap = el('#fg_outros_lista');
        if (!wrap) return;
        wrap.innerHTML = '';
        const extras = o && typeof o === 'object' ? o : {};
        const lista = Array.isArray(extras.outros_itens) ? extras.outros_itens.filter(Boolean) : [];
        if (!lista.length && String(extras.equipamento || '').trim()) {
            lista.push({ nome: String(extras.equipamento).trim(), qtd: 1, peso_kg: 0 });
        }
        lista.forEach((item) => addItemOutro(item));
        atualizarCargaFicha();
    }

    function cargaBasicaKg(st) {
        const valor = (Number(st) * Number(st)) / 10;
        if (!Number.isFinite(valor) || valor <= 0) return 0;
        if (valor > 5) return Math.round(valor);
        return valor;
    }

    function nivelCargaLite(peso, cb) {
        if (!(cb > 0)) return 0;
        if (peso <= cb) return 0;
        if (peso <= cb * 2) return 1;
        if (peso <= cb * 3) return 2;
        if (peso <= cb * 6) return 3;
        return 4;
    }

    function pesoTotalEquipamento() {
        const somar = (lista) => (lista || []).reduce((acc, item) => acc + (Number(item.peso_kg) || 0), 0);
        const outros = coletarOutros().reduce((acc, item) => acc + (Number(item.peso_kg) || 0) * (item.qtd || 1), 0);
        return somar(coletarArmaduras()) + somar(coletarEscudos()) + somar(coletarArmas()) + outros;
    }

    function atualizarCargaFicha() {
        const st = Math.trunc(num('#fg_st_valor', 10));
        const cb = cargaBasicaKg(st);
        const peso = pesoTotalEquipamento();
        const nivel = nivelCargaLite(peso, cb);
        const nomes = ['Nenhuma', 'Leve', 'Média', 'Pesada', 'Muito pesada'];
        const fatores = [1, 0.8, 0.6, 0.4, 0.2];
        const bm = Math.max(1, Math.trunc(num('#fg_mov_valor', 1)));
        document.querySelectorAll('.ficha-enc-table tbody tr').forEach((tr, idx) => {
            tr.classList.toggle('is-carga-atual', idx === nivel);
            const desl = tr.querySelector('.ficha-local-enc-d');
            if (desl) desl.value = String(Math.max(1, Math.floor(bm * fatores[idx])));
        });
        const texto = `Peso ${formatarKg(peso) || '0 kg'} · CB ${formatarKg(cb)} · carga ${nivel} ${nomes[nivel]}.`;
        const extra = peso > cb * 10 ? ' Acima de 10 × CB.' : '';
        const resumo = el('#fg_carga_resumo');
        const hint = el('#fg_carga_hint');
        if (resumo) resumo.textContent = texto + extra;
        if (hint) hint.textContent = `${texto} Deslocamento e Esquiva caem com o nível.${extra}`;
        if (!ehFichaBestiario()) {
            const vb = Number(el('#fg_vel_valor')?.value || 0);
            const base = Math.floor(Number.isFinite(vb) ? vb : bm) + 3;
            const esq = el('#fg_esquiva');
            if (esq) esq.value = String(Math.max(1, base - nivel));
        }
    }

    function metadeArredondada(nh) {
        const n = Number(nh);
        if (!Number.isFinite(n) || n <= 0) return null;
        return Math.floor(n / 2);
    }

    function nhPericiaOuDefault(nome, atributo, redutorDefault) {
        const daFicha = nhDaPericia(nome);
        if (daFicha) return daFicha;
        const base = Math.trunc(num(atributo, 10));
        return Math.max(0, base - redutorDefault);
    }

    function bonusApararArma(arma) {
        const slug = typeof arma === 'string' ? arma : (arma?.slug || '');
        const bruto = typeof arma === 'object' ? String(arma?.aparar || '').trim() : '';
        if (bruto) {
            if (/^n/i.test(bruto)) return 0;
            const n = Number(String(bruto).replace(/[^\d+-]/g, ''));
            if (Number.isFinite(n)) return n;
        }
        if (slug === 'cajado') return 2;
        if (slug === 'facao') return -1;
        return 0;
    }

    function atualizarDefesasEquipamento() {
        const arma = itemEmUso(coletarArmas());
        const escudo = itemEmUso(coletarEscudos());
        const apararInp = el('#fg_aparar');
        const bloqueioInp = el('#fg_bloqueio');
        if (apararInp) {
            let nh = null;
            let bonus = 0;
            if (arma && arma.alcance_tipo !== 'distancia') {
                nh = Number(arma.nh) || nhPericiaOuDefault(arma.pericia, '#fg_dx_valor', 5);
                bonus = bonusApararArma(arma);
            } else {
                const briga = nhDaPericia('Briga');
                const carate = nhDaPericia('Caratê') || nhDaPericia('Carate');
                const dx = Math.trunc(num('#fg_dx_valor', 10));
                nh = Math.max(dx, briga || 0, carate || 0);
            }
            const metade = metadeArredondada(nh);
            if (metade != null) apararInp.value = String(Math.max(0, 3 + metade + bonus));
        }
        if (bloqueioInp) {
            if (!escudo) {
                bloqueioInp.value = '';
            } else {
                const nh = nhPericiaOuDefault('Escudo', '#fg_dx_valor', 4);
                const metade = metadeArredondada(nh);
                bloqueioInp.value = metade == null ? '' : String(Math.max(0, 3 + metade));
            }
        }
    }

    function listasEquipamentoDeExtras(o) {
        const extras = o && typeof o === 'object' ? o : {};
        const armaduras = Array.isArray(extras.armaduras) ? extras.armaduras.filter(Boolean) : [];
        const escudos = Array.isArray(extras.escudos) ? extras.escudos.filter(Boolean) : [];
        const armas = Array.isArray(extras.armas) ? extras.armas.filter(Boolean) : [];
        if (!armaduras.length && extras.armadura && (extras.armadura.slug || extras.armadura.nome)) {
            armaduras.push({ ...extras.armadura, em_uso: true });
        }
        if (!escudos.length && extras.escudo_item && (extras.escudo_item.slug || extras.escudo_item.nome)) {
            escudos.push({ ...extras.escudo_item, em_uso: true });
        }
        const armaLegada = {
            ...(extras.arma_item || {}),
            ...(extras.arma || {}),
        };
        if (!armas.length && armaTemConteudo(armaLegada)) {
            armas.push({ ...armaLegada, em_uso: true });
        }
        return { armaduras, escudos, armas };
    }

    function preencherEquipamentos(o) {
        const listas = listasEquipamentoDeExtras(o);
        const limpar = (sel) => {
            const wrap = el(sel);
            if (wrap) wrap.innerHTML = '';
        };
        limpar('#fg_armaduras_lista');
        limpar('#fg_escudos_lista');
        limpar('#fg_armas_lista');
        listas.armaduras.forEach((item) => addItemArmadura(item));
        listas.escudos.forEach((item) => addItemEscudo(item));
        listas.armas.forEach((item) => addItemArma(item));
        aplicarEscudoEmUso();
        atualizarRdTotal();
        atualizarCargaFicha();
        atualizarDefesasEquipamento();
    }

    function abrirModalEquipamento(tipo) {
        equipModalTipo = tipo;
        const modal = el('#fg_equip_modal');
        const titulo = el('#fg_equip_modal_titulo');
        const busca = el('#fg_equip_modal_busca');
        if (!modal) return;
        const nomes = { armaduras: 'Adicionar armadura', escudos: 'Adicionar escudo', armas: 'Adicionar arma' };
        if (titulo) titulo.textContent = nomes[tipo] || 'Adicionar equipamento';
        if (busca) busca.value = '';
        modal.hidden = false;
        limparFormCriarEquipamento();
        mostrarAbaEquipamento('catalogo');
        renderizarCatalogoEquipamento();
        busca?.focus();
    }

    function fecharModalEquipamento() {
        const modal = el('#fg_equip_modal');
        if (modal) modal.hidden = true;
    }

    function mostrarAbaEquipamento(aba) {
        const catalogo = aba !== 'criar';
        el('#fg_equip_aba_catalogo')?.classList.toggle('is-ativa', catalogo);
        el('#fg_equip_aba_criar')?.classList.toggle('is-ativa', !catalogo);
        el('#fg_equip_aba_catalogo')?.setAttribute('aria-selected', catalogo ? 'true' : 'false');
        el('#fg_equip_aba_criar')?.setAttribute('aria-selected', catalogo ? 'false' : 'true');
        const painelCat = el('#fg_equip_painel_catalogo');
        const form = el('#fg_equip_form_criar');
        if (painelCat) painelCat.hidden = !catalogo;
        if (form) form.hidden = catalogo;
        if (!catalogo) {
            atualizarCamposCriarEquipamento();
            el('#fg_criar_nome')?.focus();
        }
    }

    function atualizarCamposCriarEquipamento() {
        const tipo = equipModalTipo;
        document.querySelectorAll('#fg_equip_form_criar [data-mostra]').forEach((campo) => {
            const lista = String(campo.getAttribute('data-mostra') || '').split(/\s+/);
            campo.hidden = !lista.includes(tipo);
        });
        atualizarCamposCriarArma();
        const hints = {
            armaduras: 'Armadura: nome, local, RD, custo, peso, NT e CL.',
            escudos: 'Escudo: nome, BD, RD, custo, peso, NT e CL.',
            armas: 'Arma: nome, perícia, dano, ST, peso, custo e os campos de corpo a corpo ou distância.',
        };
        const hint = el('#fg_equip_criar_hint');
        if (hint) hint.textContent = hints[tipo] || 'Preencha as estatísticas do item. Só o nome é obrigatório.';
    }

    function atualizarCamposCriarArma() {
        if (equipModalTipo !== 'armas') return;
        const distancia = String(el('#fg_criar_alcance_tipo')?.value || 'corpo') === 'distancia';
        document.querySelectorAll('#fg_equip_form_criar [data-arma]').forEach((campo) => {
            const modo = campo.getAttribute('data-arma');
            campo.hidden = distancia ? modo !== 'distancia' : modo !== 'corpo';
        });
    }

    function limparFormCriarEquipamento() {
        const form = el('#fg_equip_form_criar');
        form?.reset();
        if (el('#fg_criar_rd')) el('#fg_criar_rd').value = '0';
        if (el('#fg_criar_bd')) el('#fg_criar_bd').value = '1';
        if (el('#fg_criar_peso')) el('#fg_criar_peso').value = '0';
        if (el('#fg_criar_alcance_tipo')) el('#fg_criar_alcance_tipo').value = 'corpo';
    }

    function slugItemCustom(nome) {
        const base = String(nome || 'item')
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '')
            .toLowerCase()
            .replace(/[^a-z0-9]+/g, '_')
            .replace(/^_|_$/g, '')
            .slice(0, 40) || 'item';
        return `custom_${base}_${Date.now().toString(36)}`;
    }

    function numeroOuNulo(sel) {
        const raw = String(el(sel)?.value || '').trim();
        if (!raw) return null;
        const n = Number(raw);
        return Number.isFinite(n) ? n : null;
    }

    function salvarItemCustomizado() {
        const nome = String(el('#fg_criar_nome')?.value || '').trim();
        if (!nome) {
            Toast.error('Informe o nome do item');
            el('#fg_criar_nome')?.focus();
            return;
        }
        const comum = {
            slug: slugItemCustom(nome),
            nome,
            peso_kg: Number(el('#fg_criar_peso')?.value || 0) || 0,
            custo: numeroOuNulo('#fg_criar_custo'),
            nt: String(el('#fg_criar_nt')?.value || '').trim(),
            observacoes: String(el('#fg_criar_obs')?.value || '').trim(),
            custom: true,
            em_uso: false,
        };
        if (equipModalTipo === 'armaduras') {
            addItemArmadura({
                ...comum,
                rd: Number(el('#fg_criar_rd')?.value || 0) || 0,
                local: String(el('#fg_criar_local')?.value || '').trim(),
                cl: String(el('#fg_criar_cl')?.value || '').trim(),
            });
        } else if (equipModalTipo === 'escudos') {
            addItemEscudo({
                ...comum,
                bd: Number(el('#fg_criar_bd')?.value || 0) || 0,
                rd: Number(el('#fg_criar_rd')?.value || 0) || 0,
                cl: String(el('#fg_criar_cl')?.value || '').trim(),
            });
        } else {
            const distancia = String(el('#fg_criar_alcance_tipo')?.value || 'corpo') === 'distancia';
            const alcanceTxt = distancia
                ? String(el('#fg_criar_alcance_dist')?.value || '').trim()
                : String(el('#fg_criar_alcance_corpo')?.value || '').trim();
            addItemArma({
                ...comum,
                alcance_tipo: distancia ? 'distancia' : 'corpo',
                alcance: distancia ? 'distancia' : 'corpo',
                alcance_txt: alcanceTxt,
                pericia: String(el('#fg_criar_pericia')?.value || '').trim(),
                dano: String(el('#fg_criar_dano')?.value || '').trim(),
                tipo_dano: String(el('#fg_criar_tipo_dano')?.value || '').trim(),
                st_min: numeroOuNulo('#fg_criar_st'),
                aparar: distancia ? '' : String(el('#fg_criar_aparar')?.value || '').trim(),
                prec: distancia ? String(el('#fg_criar_prec')?.value || '').trim() : '',
                cdt: distancia ? String(el('#fg_criar_cdt')?.value || '').trim() : '',
                tiros: distancia ? String(el('#fg_criar_tiros')?.value || '').trim() : '',
            });
        }
        salvarLocal();
        limparFormCriarEquipamento();
        atualizarCamposCriarEquipamento();
        Toast.success('Item criado e adicionado à ficha');
        el('#fg_criar_nome')?.focus();
    }

    function renderizarCatalogoEquipamento() {
        const lista = el('#fg_equip_modal_lista');
        if (!lista) return;
        const cat = window.__gurpsEquipCatalogo || {};
        const itens = Array.isArray(cat[equipModalTipo]) ? cat[equipModalTipo] : [];
        const termo = String(el('#fg_equip_modal_busca')?.value || '').trim().toLowerCase();
        const filtrados = itens.filter((item) => !termo || String(item.nome || '').toLowerCase().includes(termo));
        if (!filtrados.length) {
            lista.innerHTML = '<p class="ficha-hint">Nenhum item encontrado no catálogo.</p>';
            return;
        }
        lista.innerHTML = filtrados.map((item) => (
            `<div class="ficha-equip-catalogo-linha">` +
            `<div><strong>${escapeHtmlEquip(item.nome)}</strong><span>${escapeHtmlEquip(metaEquipamento(equipModalTipo, item))}</span></div>` +
            `<button type="button" class="ficha-btn ficha-btn--ghost" data-slug="${escapeAttrEquip(item.slug)}">+ Adicionar</button>` +
            '</div>'
        )).join('');
        lista.querySelectorAll('button[data-slug]').forEach((btn) => {
            btn.addEventListener('click', () => {
                const item = itemCatalogoEquip(equipModalTipo, btn.dataset.slug);
                if (!item) return;
                if (equipModalTipo === 'armaduras') addItemArmadura({ ...item, em_uso: false });
                if (equipModalTipo === 'escudos') addItemEscudo({ ...item, em_uso: false });
                if (equipModalTipo === 'armas') addItemArma({ ...item, em_uso: false });
                salvarLocal();
            });
        });
    }

    function racaAtual() {
        const slug = str('#fg_raca') || 'humano';
        return (window.__gurpsFantasyRacas || []).find((x) => x.slug === slug) || null;
    }

    function atualizarHintRaca() {
        const hint = el('#fg_raca_hint');
        const raca = racaAtual();
        window.__gurpsRacaCusto = raca ? Number(raca.custo || 0) : 0;
        if (!hint) return;
        const aplicada = window.__gurpsRacaAplicada;
        if (!raca || raca.slug === 'humano') {
            hint.textContent = aplicada === 'humano'
                ? 'Humano: sem custo racial.'
                : 'Humano: sem custo racial. Clique no botão só se quiser registrar a raça.';
        } else {
            const mods = raca.mods || {};
            const partes = Object.keys(mods).map((k) => `${k.toUpperCase()} ${mods[k] > 0 ? '+' : ''}${mods[k]}`);
            const tracos = (raca.tracos || []).join(', ');
            const rd = raca.rd ? ` RD racial ${raca.rd}.` : '';
            const ja = aplicada === raca.slug ? ' Já aplicada nesta ficha.' : '';
            hint.textContent = `${raca.nome}: ${raca.custo} pts. ${partes.join(', ') || 'sem mods de atributo'}.${rd}${tracos ? ` Traços: ${tracos}.` : ''}${ja}`;
        }
        atualizarResumoPontosListas();
        atualizarRdTotal();
        const btn = el('#fg_raca_aplicar');
        if (btn) btn.disabled = Boolean(aplicada && aplicada === (raca && raca.slug));
    }

    function moduloFantasyAtivo() {
        if (window.GurpsFichaModulos) return window.GurpsFichaModulos.estaAtivo('fantasy');
        return str('#fg_ambientacao') === 'fantasy';
    }

    function atualizarVisibilidadeRaca() {
        const fantasy = moduloFantasyAtivo();
        if (!fantasy) {
            setVal('#fg_raca', 'humano');
            window.__gurpsRacaCusto = 0;
        }
        atualizarHintRaca();
        atualizarMarcaFicha();
        window.GurpsFichaModulos?.aplicarNaFicha();
    }

    function marcaFichaAtual() {
        if (window.GurpsFichaModulos?.marcaAtiva) return window.GurpsFichaModulos.marcaAtiva();
        return {
            icone: moduloFantasyAtivo() ? '🏰' : '📋',
            titulo: moduloFantasyAtivo() ? 'Ficha GURPS Fantasy' : 'Ficha GURPS',
            lead: moduloFantasyAtivo()
                ? 'Escolha a raça de Yrth, aplique os atributos e salve a ficha.'
                : 'Preencha na ordem: quem é o personagem, atributos, perícias e equipamento. Depois salve.',
            brand: moduloFantasyAtivo() ? 'GURPS Fantasy' : 'GURPS',
            sub: moduloFantasyAtivo() ? 'Yrth · ficha de personagem' : 'Ficha de personagem',
            badge: moduloFantasyAtivo() ? 'GURPS Fantasy' : 'GURPS',
            documento: moduloFantasyAtivo()
                ? 'Ficha de personagem — GURPS Fantasy · Arena TTRPG'
                : 'Ficha de personagem — GURPS · Arena TTRPG',
            dashboard: 'dashboard.html',
        };
    }

    function urlDashboardFicha() {
        const marca = marcaFichaAtual();
        if (marca.dashboard && marca.dashboard !== 'dashboard.html') return marca.dashboard;
        return 'dashboard.html';
    }

    function configurarVoltarFicha() {
        const btn = el('#btnVoltarFicha');
        if (btn) btn.setAttribute('href', urlDashboardFicha());
    }

    function atualizarTituloPersonagem(nome) {
        const titulo = el('#fg_header_titulo');
        if (!titulo || !nome) return;
        const marca = marcaFichaAtual();
        titulo.textContent = `${marca.icone} ${nome}`;
    }

    function atualizarMarcaFicha() {
        const marca = marcaFichaAtual();
        const titulo = el('#fg_header_titulo');
        const lead = el('#fg_header_lead');
        const brand = document.querySelector('.ficha-brand');
        const sub = document.querySelector('.ficha-subbrand');
        const badge = el('#badgeJogo');
        const nome = str('#fg_nome');
        if (titulo) titulo.textContent = nome ? `${marca.icone} ${nome}` : `${marca.icone} ${marca.titulo}`;
        if (lead) lead.textContent = marca.lead;
        if (brand) brand.textContent = marca.brand;
        if (sub) sub.textContent = marca.sub;
        if (badge) badge.textContent = marca.badge;
        document.title = marca.documento;
        configurarVoltarFicha();
        atualizarChipsFicha();
    }

    function aplicarAmbientacaoInicial() {
        const extras = window.__gurpsFichaExtrasCarregados || {};
        const fantasy =
            params.get('ambientacao') === 'fantasy' ||
            extras.ambientacao === 'fantasy' ||
            str('#fg_ambientacao') === 'fantasy';
        const temMagias = Array.isArray(extras.magias) && extras.magias.length > 0;
        const supers = Boolean(
            extras.supers &&
                (extras.supers.origem ||
                    (Array.isArray(extras.supers.vantagens) && extras.supers.vantagens.length))
        );
        if (window.GurpsFichaModulos) {
            window.GurpsFichaModulos.definir(
                window.GurpsFichaModulos.padrao({
                    fantasy,
                    temMagias,
                    supers,
                    salvos: extras.modulos,
                }),
                { silencioso: true }
            );
        } else if (fantasy) {
            setVal('#fg_ambientacao', 'fantasy');
        }
        atualizarVisibilidadeRaca();
    }

    function rdRacialAtual() {
        if (!moduloFantasyAtivo()) return 0;
        const raca = racaAtual();
        return raca ? Number(raca.rd || 0) || 0 : 0;
    }

    function atualizarRdTotal() {
        const box = el('#fg_rd_total');
        if (!box) return;
        const armadura = itemEmUso(coletarArmaduras());
        const rdNatural = Number(window.__gurpsRdNatural || 0) || 0;
        const rd = rdNatural + (armadura ? Number(armadura.rd || 0) : 0) + rdRacialAtual();
        box.textContent = String(rd);
    }

    function aplicarModsRaca() {
        const raca = racaAtual();
        if (!raca) return;
        if (window.__gurpsRacaAplicada === raca.slug) {
            Toast.info('Os modificadores desta raça já foram aplicados.');
            return;
        }
        if (window.__gurpsRacaAplicada && window.__gurpsRacaAplicada !== raca.slug) {
            Toast.error('Já há uma raça aplicada. Se trocar de raça, ajuste os atributos à mão.');
            return;
        }
        const mods = raca.mods || {};
        const bump = (sel, delta) => {
            if (!delta) return;
            const n = el(sel);
            if (!n) return;
            n.value = String((Number(n.value || 0) || 0) + Number(delta));
            n.dispatchEvent(new Event('input'));
        };
        bump('#fg_st_valor', mods.st);
        bump('#fg_dx_valor', mods.dx);
        bump('#fg_iq_valor', mods.iq);
        bump('#fg_ht_valor', mods.ht);
        bump('#fg_hp_valor', mods.pv);
        bump('#fg_fp_valor', mods.fadiga);
        bump('#fg_will_valor', mods.vontade);
        bump('#fg_per_valor', mods.per);
        if (raca.deslocamento) bump('#fg_mov_valor', raca.deslocamento);
        aplicarCustosXpBasicSet();
        const iqRacial = Math.trunc(num('#fg_iq_valor', 10));
        if (mods.vontade) {
            const w = el('#fg_will_valor');
            if (w) w.value = String(iqRacial + Number(mods.vontade));
        }
        if (mods.per) {
            const p = el('#fg_per_valor');
            if (p) p.value = String(iqRacial + Number(mods.per));
        }
        aplicarCustosXpBasicSet();
        window.__gurpsRacaAplicada = raca.slug;
        atualizarHintRaca();
        salvarLocal();
        Toast.success(`Raça ${raca.nome} aplicada. Confira os valores e salve a ficha.`);
    }

    function nhDaPericia(nomePericia) {
        const alvo = String(nomePericia || '').trim().toLowerCase();
        if (!alvo) return null;
        const rows = Array.from(document.querySelectorAll('.fg-row-per'));
        for (const row of rows) {
            const nome = String(row.querySelector('.fg-per-nome')?.value || '').trim().toLowerCase();
            if (nome && (nome === alvo || nome.includes(alvo) || alvo.includes(nome))) {
                const nh = Number(row.querySelector('.fg-per-nh')?.value || 0);
                if (Number.isFinite(nh) && nh > 0) return nh;
            }
        }
        return null;
    }

    function alcanceTextoArma(dados, cat) {
        if (dados?.alcance_txt) return String(dados.alcance_txt);
        const raw = String(dados?.alcance || '').trim();
        if (raw && raw !== 'distancia' && raw !== 'corpo_a_corpo') return raw;
        return cat?.alcance_txt ? String(cat.alcance_txt) : '';
    }

    function statsArmaDoCatalogo(item) {
        const dano = String(item?.dano || '');
        const stats = {
            golp: '',
            bal: '',
            nh: '',
            prec: item?.prec != null ? String(item.prec) : '',
            alcance: item?.alcance_txt ? String(item.alcance_txt) : '',
            cdt: item?.cdt != null ? String(item.cdt) : '',
            tiros: item?.tiros != null ? String(item.tiros) : '',
        };
        if (dano.startsWith('gdp')) stats.golp = dano.replace('gdp', 'GDP');
        if (dano.startsWith('bal')) stats.bal = dano.replace('bal', 'BAL');
        if (/^\d+d/.test(dano)) stats.golp = dano;
        const nh = nhDaPericia(item?.pericia) || Number(el('#fg_dx_valor')?.value || 10);
        if (nh) stats.nh = String(nh);
        return stats;
    }

    const TABELA_VELOCIDADE_DISTANCIA = [
        ['2 m', 0], ['3 m', -1], ['5 m', -2], ['7 m', -3], ['10 m', -4],
        ['15 m', -5], ['20 m', -6], ['30 m', -7], ['50 m', -8], ['70 m', -9],
        ['100 m', -10], ['150 m', -11], ['200 m', -12], ['300 m', -13],
        ['500 m', -14], ['700 m', -15], ['1 km', -16],
    ];

    function preencherTabelaVelocidadeAlcance() {
        const sel = el('#fg_vel_alcance');
        if (!sel || sel.options.length > 1) return;
        TABELA_VELOCIDADE_DISTANCIA.forEach(([medida, mod]) => {
            const opt = document.createElement('option');
            opt.value = medida;
            opt.textContent = `${medida} (${mod})`;
            sel.appendChild(opt);
        });
    }

    function atualizarHintVelocidadeAlcance() {
        const hint = el('#fg_vel_alcance_hint');
        const medida = str('#fg_vel_alcance');
        if (!hint) return;
        const linha = TABELA_VELOCIDADE_DISTANCIA.find((x) => x[0] === medida);
        hint.textContent = linha
            ? `A ${linha[0]}, o ataque à distância recebe ${linha[1]}.`
            : 'Modificador de ataque à distância conforme a tabela 4E.';
    }

    function aplicarTemplateFantasy() {
        const slug = str('#fg_template');
        const item = (window.__gurpsFantasyTemplates || []).find((x) => x.slug === slug);
        const hint = el('#fg_template_hint');
        if (!item) {
            if (hint) hint.textContent = 'Opcional. Preenche o conceito se estiver vazio.';
            salvarLocal();
            return;
        }
        if (hint) hint.textContent = `${item.nome}: cerca de ${item.pontos} pontos.`;
        const conceito = el('#fg_conceito');
        if (conceito && !String(conceito.value || '').trim()) conceito.value = item.nome;
        salvarLocal();
    }

    function percentualCatalogo(lista, nomes) {
        let total = 0;
        String(nomes || '')
            .split(',')
            .map((s) => s.trim())
            .filter(Boolean)
            .forEach((nome) => {
                const item = (lista || []).find((x) => x.nome === nome);
                if (item && item.percentual != null) total += Number(item.percentual) || 0;
            });
        return total;
    }

    function custoSupersCalculado(tr) {
        const tipo = tr.querySelector('.fg-supers-tipo')?.value || 'vantagem';
        const nome = tr.querySelector('.fg-supers-nome')?.value?.trim();
        const nivel = Number(tr.querySelector('.fg-supers-nivel')?.value || 1) || 1;
        const cat = window.__gurpsSupers || {};
        let base = 0;
        if (tipo === 'poder') {
            const item = (cat.poderes || []).find((x) => x.nome === nome);
            if (item && item.cn != null) base = Number(item.cn) * Math.max(1, nivel);
        } else {
            const item = (cat.vantagens || []).find((x) => x.nome === nome);
            if (item && item.custo != null) base = Number(item.custo) || 0;
        }
        const pct =
            percentualCatalogo(cat.amplificacoes, tr.querySelector('.fg-supers-ampl')?.value) +
            percentualCatalogo(cat.limitacoes, tr.querySelector('.fg-supers-limit')?.value);
        if (!base) return null;
        return Math.round(base * (1 + pct / 100));
    }

    function coletarSupers() {
        return Array.from(document.querySelectorAll('.fg-row-supers')).map((row) => {
            const nome = row.querySelector('.fg-supers-nome')?.value?.trim();
            if (!nome) return null;
            return {
                tipo: row.querySelector('.fg-supers-tipo')?.value || 'vantagem',
                nome,
                nivel: Number(row.querySelector('.fg-supers-nivel')?.value || 0) || 0,
                amplificacoes: row.querySelector('.fg-supers-ampl')?.value?.trim() || '',
                limitacoes: row.querySelector('.fg-supers-limit')?.value?.trim() || '',
                custo: Number(row.querySelector('.fg-supers-custo')?.value || 0) || 0,
            };
        }).filter(Boolean);
    }

    function addRowSupers(dados) {
        const tb = el('#fg_supers_wrap');
        if (!tb) return;
        const tr = document.createElement('tr');
        tr.className = 'fg-row-supers';
        tr.innerHTML =
            '<td><select class="fg-supers-tipo"><option value="vantagem">Vantagem</option><option value="poder">Poder</option></select></td>' +
            '<td><input class="fg-supers-nome" type="text" placeholder="Nome" list="dlGurpsSupers" autocomplete="off" /></td>' +
            '<td><input class="fg-supers-nivel" type="number" min="1" value="1" /></td>' +
            '<td><input class="fg-supers-ampl" type="text" placeholder="ex.: Corte" list="dlGurpsSupersAmpl" autocomplete="off" /></td>' +
            '<td><input class="fg-supers-limit" type="text" placeholder="ex.: Sem Projeção" list="dlGurpsSupersLimit" autocomplete="off" /></td>' +
            '<td><input class="fg-supers-custo" type="number" value="0" /></td>' +
            '<td><button type="button" class="ficha-btn ficha-btn--icon ficha-btn--ghost" aria-label="Remover">✕</button></td>';
        const aplicarCatalogo = () => {
            const tipo = tr.querySelector('.fg-supers-tipo').value;
            tr.querySelector('.fg-supers-nome').setAttribute(
                'list',
                tipo === 'poder' ? 'dlGurpsSupersPoderes' : 'dlGurpsSupers'
            );
            const calc = custoSupersCalculado(tr);
            if (calc != null) tr.querySelector('.fg-supers-custo').value = String(calc);
            atualizarResumoPontosListas();
        };
        tr.querySelector('.fg-supers-tipo').addEventListener('change', aplicarCatalogo);
        tr.querySelector('.fg-supers-nome').addEventListener('change', aplicarCatalogo);
        tr.querySelector('.fg-supers-nivel').addEventListener('input', aplicarCatalogo);
        tr.querySelector('.fg-supers-ampl').addEventListener('change', aplicarCatalogo);
        tr.querySelector('.fg-supers-limit').addEventListener('change', aplicarCatalogo);
        tr.querySelector('.fg-supers-custo').addEventListener('input', atualizarResumoPontosListas);
        tr.querySelector('button').addEventListener('click', () => {
            tr.remove();
            atualizarResumoPontosListas();
        });
        if (dados) {
            tr.querySelector('.fg-supers-tipo').value = dados.tipo === 'poder' ? 'poder' : 'vantagem';
            tr.querySelector('.fg-supers-nome').value = dados.nome || '';
            tr.querySelector('.fg-supers-nivel').value = dados.nivel || 1;
            tr.querySelector('.fg-supers-ampl').value = dados.amplificacoes || '';
            tr.querySelector('.fg-supers-limit').value = dados.limitacoes || '';
            tr.querySelector('.fg-supers-custo').value = dados.custo != null ? dados.custo : 0;
            aplicarCatalogo();
            if (dados.custo != null) tr.querySelector('.fg-supers-custo').value = dados.custo;
        }
        tb.appendChild(tr);
        atualizarResumoPontosListas();
    }

    function coletarMagias() {
        return Array.from(document.querySelectorAll('.fg-row-mag')).map((row) => {
            const nome = row.querySelector('.fg-mag-nome')?.value?.trim();
            if (!nome) return null;
            return {
                nome,
                nh: Number(row.querySelector('.fg-mag-nh')?.value || 0) || 0,
                custo: Number(row.querySelector('.fg-mag-custo')?.value || 0) || 0,
            };
        }).filter(Boolean);
    }

    function addRowMagia(dados) {
        const tb = el('#fg_mag_wrap');
        if (!tb) return;
        const tr = document.createElement('tr');
        tr.className = 'fg-row-mag';
        tr.innerHTML =
            '<td><input class="fg-mag-nome" type="text" placeholder="Magia" list="dlGurpsMagias" autocomplete="off" /></td>' +
            '<td><input class="fg-mag-nh" type="number" value="12" /></td>' +
            '<td><input class="fg-mag-custo" type="number" value="1" /></td>' +
            '<td><button type="button" class="ficha-btn ficha-btn--icon ficha-btn--ghost" aria-label="Remover">✕</button></td>';
        if (dados) {
            tr.querySelector('.fg-mag-nome').value = dados.nome || '';
            tr.querySelector('.fg-mag-nh').value = dados.nh != null ? dados.nh : 12;
            tr.querySelector('.fg-mag-custo').value = dados.custo != null ? dados.custo : 1;
        }
        const aplicarCatalogo = () => {
            const item = itemGrimorio(tr.querySelector('.fg-mag-nome')?.value);
            if (item && item.custo_pf != null && !dados) {
                tr.querySelector('.fg-mag-custo').value = item.custo_pf;
            }
            atualizarHintMagia(tr);
        };
        tr.querySelector('.fg-mag-nome').addEventListener('change', aplicarCatalogo);
        tr.querySelector('.fg-mag-nome').addEventListener('focus', () => atualizarHintMagia(tr));
        tr.querySelector('button').addEventListener('click', () => {
            tr.remove();
            atualizarResumoPontosListas();
        });
        tr.querySelector('.fg-mag-custo').addEventListener('input', atualizarResumoPontosListas);
        if (dados) atualizarHintMagia(tr);
        tb.appendChild(tr);
        atualizarResumoPontosListas();
    }

    function preencherMagias(lista) {
        const tb = el('#fg_mag_wrap');
        if (!tb) return;
        tb.innerHTML = '';
        (lista || []).forEach((m) => addRowMagia(m));
    }

    function preencherSupers(lista) {
        const tb = el('#fg_supers_wrap');
        if (!tb) return;
        tb.innerHTML = '';
        (lista || []).forEach((m) => addRowSupers(m));
    }

    async function popularCatalogosExtras() {
        try {
            const eq = await svc.catalogoEquipamentos();
            window.__gurpsEquipCatalogo = eq;
            atualizarRdTotal();
            atualizarCargaFicha();
        } catch (e) {
            console.warn('Catálogo de equipamentos', e);
        }
        try {
            const fan = await svc.catalogoFantasy();
            window.__gurpsFantasyRacas = fan.racas || [];
            window.__gurpsFantasyTemplates = fan.templates || [];
            const sel = el('#fg_raca');
            if (sel) {
                sel.innerHTML = '';
                window.__gurpsFantasyRacas.forEach((r) => {
                    const o = document.createElement('option');
                    o.value = r.slug;
                    o.textContent = `${r.nome} (${r.custo} pts)`;
                    sel.appendChild(o);
                });
            }
            const tpl = el('#fg_template');
            if (tpl) {
                tpl.innerHTML = '<option value="">— escolher —</option>';
                window.__gurpsFantasyTemplates.forEach((item) => {
                    const o = document.createElement('option');
                    o.value = item.slug;
                    o.textContent = `${item.nome} (${item.pontos} pts)`;
                    tpl.appendChild(o);
                });
            }
        } catch (e) {
            console.warn('Catálogo Fantasy', e);
        }
    }
})();

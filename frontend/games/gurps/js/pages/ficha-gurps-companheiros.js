/**
 * Caixas Montaria/Familiar e Condução da ficha GURPS.
 * Stats mecânicos do Deluxe 4E; persistência em extras.
 */
(function () {
    const el = (sel) => document.querySelector(sel);
    const svc = new GurpsPersonagemService();
    let modalTipo = 'montaria';
    let onChange = () => {};

    const ST_DANO = {
        1: ['1d-6', '1d-5'], 2: ['1d-6', '1d-5'], 3: ['1d-5', '1d-4'], 4: ['1d-5', '1d-4'],
        5: ['1d-4', '1d-3'], 6: ['1d-4', '1d-3'], 7: ['1d-3', '1d-2'], 8: ['1d-3', '1d-2'],
        9: ['1d-2', '1d-1'], 10: ['1d-2', '1d'], 11: ['1d-1', '1d+1'], 12: ['1d-1', '1d+2'],
        13: ['1d', '2d-1'], 14: ['1d', '2d'], 15: ['1d+1', '2d+1'], 16: ['1d+1', '2d+2'],
        17: ['1d+2', '3d-1'], 18: ['1d+2', '3d'], 19: ['2d-1', '3d+1'], 20: ['2d-1', '3d+2'],
        21: ['2d', '4d-1'], 22: ['2d', '4d'], 23: ['2d+1', '4d+1'], 24: ['2d+1', '4d+2'],
        25: ['2d+2', '5d-1'], 26: ['2d+2', '5d'], 27: ['3d-1', '5d+1'], 28: ['3d-1', '5d+1'],
        29: ['3d', '5d+2'], 30: ['3d', '6d-1'],
    };

    function danoPorSt(st) {
        let s = Math.trunc(Number(st));
        if (!Number.isFinite(s) || s < 1) s = 1;
        if (s > 30) s = 30;
        return ST_DANO[s] || ['1d-2', '1d'];
    }

    function escapeHtml(valor) {
        return String(valor || '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function escapeAttr(valor) {
        return escapeHtml(valor).replace(/'/g, '&#39;');
    }

    function numOrNull(sel) {
        const raw = String(el(sel)?.value || '').trim();
        if (!raw) return null;
        const n = Number(raw);
        return Number.isFinite(n) ? n : null;
    }

    function slugCustom(nome) {
        const base = String(nome || 'item')
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '')
            .toLowerCase()
            .replace(/[^a-z0-9]+/g, '_')
            .replace(/^_|_$/g, '')
            .slice(0, 40) || 'item';
        return `custom_${base}_${Date.now().toString(36)}`;
    }

    function custoBaseAliado(percentual) {
        const p = Number(percentual) || 0;
        if (p <= 0) return 0;
        if (p <= 25) return 1;
        if (p <= 50) return 2;
        if (p <= 75) return 3;
        if (p <= 100) return 5;
        if (p <= 150) return 10;
        return 10 + Math.ceil((p - 150) / 50) * 5;
    }

    function aplicarFrequencia(custo, freq) {
        const mapa = { constantemente: 4, quase: 3, bastante: 2, frequente: 1, esporadico: 0.5 };
        return Math.ceil(custo * (mapa[freq] ?? 1));
    }

    function aplicarModificador(custo, pct) {
        return Math.ceil(custo * (1 + (Number(pct) || 0) / 100));
    }

    function recalcularCustoFamiliar() {
        if (String(el('#fg_mon_tipo')?.value) !== 'familiar') return;
        const pts = Number(el('#fg_mon_pts')?.value || 0);
        const ptsPj = Number(el('#fg_mon_pts_pj')?.value || 0);
        let pct = Number(el('#fg_mon_pct')?.value || 0);
        if (pts > 0 && ptsPj > 0) {
            pct = Math.ceil((pts / ptsPj) * 100);
            if (el('#fg_mon_pct')) el('#fg_mon_pct').value = String(pct);
        }
        const base = custoBaseAliado(pct);
        const comFreq = aplicarFrequencia(base, String(el('#fg_mon_freq')?.value || 'frequente'));
        const total = aplicarModificador(comFreq, el('#fg_mon_mod')?.value);
        if (el('#fg_mon_custo_pts') && total) el('#fg_mon_custo_pts').value = String(total);
    }

    function atualizarCamposFamiliar() {
        const familiar = String(el('#fg_mon_tipo')?.value) === 'familiar';
        document.querySelectorAll('#fg_comp_form_montaria [data-familiar]').forEach((campo) => {
            campo.hidden = !familiar;
        });
        const hint = el('#fg_comp_criar_hint');
        if (!hint || modalTipo !== 'montaria') return;
        hint.textContent = familiar
            ? 'Familiar: IQ sobe no mínimo para 6. O custo em pontos segue Aliado (percentual, frequência e modificadores).'
            : 'Montaria: ST, DX, IQ, HT, PV, PF, deslocamento, RD, dano e custo em $.';
        recalcularCustoFamiliar();
    }

    function metaMontaria(item) {
        const partes = [];
        if (item.tipo) partes.push(item.tipo);
        if (item.st != null) partes.push(`ST ${item.st}`);
        if (item.pv != null) partes.push(`PV ${item.pv_atual ?? item.pv}/${item.pv}`);
        if (item.deslocamento != null) partes.push(`Desl. ${item.deslocamento}`);
        if (item.rd) partes.push(`RD ${item.rd}`);
        if (item.custo != null && item.custo !== '') partes.push(`$ ${item.custo}`);
        if (item.tipo === 'familiar' && item.custo_pontos != null) partes.push(`${item.custo_pontos} pts`);
        return partes.join(' · ');
    }

    function metaVeiculo(item) {
        const partes = [];
        if (item.nt) partes.push(`NT ${item.nt}`);
        if (item.pericia) partes.push(item.pericia);
        if (item.pv != null) partes.push(`PV ${item.pv_atual ?? item.pv}/${item.pv}`);
        if (item.mnb != null && item.ie != null) partes.push(`Mnb/IE ${item.mnb}/${item.ie}`);
        if (item.rd) partes.push(`RD ${item.rd}`);
        if (item.vel_max != null && item.vel_max !== '') partes.push(`Vel. ${item.vel_max}`);
        return partes.join(' · ');
    }

    function listaDoWrap(sel) {
        return Array.from(document.querySelectorAll(`${sel} .ficha-equip-item`));
    }

    function addMontaria(dados) {
        const wrap = el('#fg_montarias_lista');
        if (!wrap || !dados) return;
        const row = document.createElement('article');
        row.className = 'ficha-equip-item';
        const item = { ...dados };
        if (item.pv == null) item.pv = item.st;
        if (item.pf == null) item.pf = item.ht;
        if (item.pv_atual == null) item.pv_atual = item.pv;
        if (item.pf_atual == null) item.pf_atual = item.pf;
        row.dataset.json = JSON.stringify(item);
        const emUso = Boolean(item.em_uso) || !listaDoWrap('#fg_montarias_lista').length;
        row.innerHTML =
            '<div class="ficha-equip-item-topo">' +
            `<div><span class="ficha-equip-item-nome">${escapeHtml(item.nome || 'Criatura')}</span>` +
            `<span class="ficha-equip-item-meta">${escapeHtml(metaMontaria(item))}</span></div>` +
            '<div class="ficha-equip-item-acoes">' +
            `<label class="ficha-equip-uso"><input class="fg-equip-uso" type="radio" name="fg_montaria_uso" ${emUso ? 'checked' : ''} /> Em uso</label>` +
            '<button type="button" class="ficha-btn ficha-btn--icon ficha-btn--ghost" aria-label="Remover">✕</button>' +
            '</div></div>' +
            '<div class="ficha-comp-vitais">' +
            `<label>PV atual<input class="fg-mon-pv-atual" type="number" min="0" value="${escapeAttr(item.pv_atual)}" /></label>` +
            `<label>PF atual<input class="fg-mon-pf-atual" type="number" min="0" value="${escapeAttr(item.pf_atual)}" /></label>` +
            '</div>';
        const apos = () => {
            listaDoWrap('#fg_montarias_lista').forEach((r) => {
                r.classList.toggle('is-uso', Boolean(r.querySelector('.fg-equip-uso')?.checked));
            });
            onChange();
        };
        row.querySelector('.fg-equip-uso')?.addEventListener('change', apos);
        row.querySelectorAll('.fg-mon-pv-atual, .fg-mon-pf-atual').forEach((inp) => inp.addEventListener('change', apos));
        row.querySelector('button')?.addEventListener('click', () => {
            row.remove();
            apos();
        });
        wrap.appendChild(row);
        row.classList.toggle('is-uso', emUso);
    }

    function addVeiculo(dados) {
        const wrap = el('#fg_veiculos_lista');
        if (!wrap || !dados) return;
        const row = document.createElement('article');
        row.className = 'ficha-equip-item';
        const item = { ...dados };
        if (item.pv_atual == null) item.pv_atual = item.pv;
        row.dataset.json = JSON.stringify(item);
        const emUso = Boolean(item.em_uso) || !listaDoWrap('#fg_veiculos_lista').length;
        row.innerHTML =
            '<div class="ficha-equip-item-topo">' +
            `<div><span class="ficha-equip-item-nome">${escapeHtml(item.nome || 'Veículo')}</span>` +
            `<span class="ficha-equip-item-meta">${escapeHtml(metaVeiculo(item))}</span></div>` +
            '<div class="ficha-equip-item-acoes">' +
            `<label class="ficha-equip-uso"><input class="fg-equip-uso" type="radio" name="fg_veiculo_uso" ${emUso ? 'checked' : ''} /> Em uso</label>` +
            '<button type="button" class="ficha-btn ficha-btn--icon ficha-btn--ghost" aria-label="Remover">✕</button>' +
            '</div></div>' +
            '<div class="ficha-comp-vitais">' +
            `<label>PV atual<input class="fg-vei-pv-atual" type="number" min="0" value="${escapeAttr(item.pv_atual)}" /></label>` +
            `<label>HT<input class="fg-vei-ht-card" type="text" value="${escapeAttr(item.ht || '')}" /></label>` +
            '</div>';
        const apos = () => {
            listaDoWrap('#fg_veiculos_lista').forEach((r) => {
                r.classList.toggle('is-uso', Boolean(r.querySelector('.fg-equip-uso')?.checked));
            });
            onChange();
        };
        row.querySelector('.fg-equip-uso')?.addEventListener('change', apos);
        row.querySelectorAll('.fg-vei-pv-atual, .fg-vei-ht-card').forEach((inp) => inp.addEventListener('change', apos));
        row.querySelector('button')?.addEventListener('click', () => {
            row.remove();
            apos();
        });
        wrap.appendChild(row);
        row.classList.toggle('is-uso', emUso);
    }

    function coletarMontarias() {
        return listaDoWrap('#fg_montarias_lista').map((row) => {
            let item = {};
            try { item = JSON.parse(row.dataset.json || '{}'); } catch (e) { item = {}; }
            item.pv_atual = Number(row.querySelector('.fg-mon-pv-atual')?.value || item.pv_atual || 0);
            item.pf_atual = Number(row.querySelector('.fg-mon-pf-atual')?.value || item.pf_atual || 0);
            item.em_uso = Boolean(row.querySelector('.fg-equip-uso')?.checked);
            return item.nome ? item : null;
        }).filter(Boolean);
    }

    function coletarVeiculos() {
        return listaDoWrap('#fg_veiculos_lista').map((row) => {
            let item = {};
            try { item = JSON.parse(row.dataset.json || '{}'); } catch (e) { item = {}; }
            item.pv_atual = Number(row.querySelector('.fg-vei-pv-atual')?.value || item.pv_atual || 0);
            item.ht = String(row.querySelector('.fg-vei-ht-card')?.value || item.ht || '');
            item.em_uso = Boolean(row.querySelector('.fg-equip-uso')?.checked);
            return item.nome ? item : null;
        }).filter(Boolean);
    }

    function preencher(extras) {
        const o = extras && typeof extras === 'object' ? extras : {};
        const montWrap = el('#fg_montarias_lista');
        const veiWrap = el('#fg_veiculos_lista');
        if (montWrap) montWrap.innerHTML = '';
        if (veiWrap) veiWrap.innerHTML = '';
        (Array.isArray(o.montarias_familiares) ? o.montarias_familiares : []).forEach((item) => addMontaria(item));
        (Array.isArray(o.veiculos) ? o.veiculos : []).forEach((item) => addVeiculo(item));
    }

    function catalogoAtual() {
        if (modalTipo === 'veiculo') return window.__gurpsVeiculosCatalogo || [];
        return window.__gurpsMontariasCatalogo || [];
    }

    function renderCatalogo() {
        const lista = el('#fg_comp_modal_lista');
        if (!lista) return;
        const termo = String(el('#fg_comp_modal_busca')?.value || '').trim().toLowerCase();
        const itens = catalogoAtual().filter((item) => !termo || String(item.nome || '').toLowerCase().includes(termo));
        if (!itens.length) {
            lista.innerHTML = '<p class="ficha-hint">Nenhum item encontrado no catálogo.</p>';
            return;
        }
        lista.innerHTML = itens.map((item) => {
            const meta = modalTipo === 'veiculo' ? metaVeiculo(item) : metaMontaria(item);
            return `<div class="ficha-equip-catalogo-linha">` +
                `<div><strong>${escapeHtml(item.nome)}</strong><span>${escapeHtml(meta)}</span></div>` +
                `<button type="button" class="ficha-btn ficha-btn--ghost" data-slug="${escapeAttr(item.slug)}">+ Adicionar</button>` +
                '</div>';
        }).join('');
        lista.querySelectorAll('button[data-slug]').forEach((btn) => {
            btn.addEventListener('click', () => {
                const item = catalogoAtual().find((x) => x.slug === btn.dataset.slug);
                if (!item) return;
                if (modalTipo === 'veiculo') addVeiculo({ ...item, custom: false, em_uso: false });
                else addMontaria({ ...item, custom: false, em_uso: false });
                onChange();
            });
        });
    }

    function mostrarAba(aba) {
        const catalogo = aba !== 'criar';
        el('#fg_comp_aba_catalogo')?.classList.toggle('is-ativa', catalogo);
        el('#fg_comp_aba_criar')?.classList.toggle('is-ativa', !catalogo);
        const painel = el('#fg_comp_painel_catalogo');
        const form = el('#fg_comp_form_criar');
        if (painel) painel.hidden = !catalogo;
        if (form) form.hidden = catalogo;
        const formMon = el('#fg_comp_form_montaria');
        const formVei = el('#fg_comp_form_veiculo');
        if (formMon) formMon.hidden = modalTipo !== 'montaria';
        if (formVei) formVei.hidden = modalTipo !== 'veiculo';
        if (!catalogo) {
            if (modalTipo === 'montaria') atualizarCamposFamiliar();
            else if (el('#fg_comp_criar_hint')) {
                el('#fg_comp_criar_hint').textContent = 'Veículo: ST/PV, Mnb/IE, HT, deslocamento, carga, RD, ocupantes e perícia.';
            }
        }
    }

    function abrirModal(tipo) {
        modalTipo = tipo;
        const modal = el('#fg_comp_modal');
        if (!modal) return;
        const titulo = el('#fg_comp_modal_titulo');
        const lead = el('#fg_comp_modal_lead');
        if (titulo) titulo.textContent = tipo === 'veiculo' ? 'Adicionar veículo' : 'Adicionar montaria ou familiar';
        if (lead) {
            lead.textContent = tipo === 'veiculo'
                ? 'Catálogo das tabelas de veículos ou criação do zero.'
                : 'Catálogo de montarias e familiares típicos, ou criação do zero.';
        }
        if (el('#fg_comp_modal_busca')) el('#fg_comp_modal_busca').value = '';
        el('#fg_comp_form_criar')?.reset();
        modal.hidden = false;
        mostrarAba('catalogo');
        renderCatalogo();
        el('#fg_comp_modal_busca')?.focus();
    }

    function fecharModal() {
        const modal = el('#fg_comp_modal');
        if (modal) modal.hidden = true;
    }

    function salvarCustom() {
        if (modalTipo === 'veiculo') {
            const nome = String(el('#fg_vei_nome')?.value || '').trim();
            if (!nome) {
                Toast.error('Informe o nome do veículo');
                el('#fg_vei_nome')?.focus();
                return;
            }
            const pv = Number(el('#fg_vei_pv')?.value || 0) || 0;
            const semMotor = String(el('#fg_vei_sem_motor')?.value) === '1';
            addVeiculo({
                slug: slugCustom(nome),
                nome,
                nt: String(el('#fg_vei_nt')?.value || '').trim(),
                categoria: String(el('#fg_vei_cat')?.value || 'terrestre'),
                pericia: String(el('#fg_vei_pericia')?.value || '').trim(),
                st: semMotor ? 0 : pv,
                pv,
                pv_atual: pv,
                sem_forca_motriz: semMotor,
                mnb: Number(el('#fg_vei_mnb')?.value || 0) || 0,
                ie: Number(el('#fg_vei_ie')?.value || 0) || 0,
                ht: String(el('#fg_vei_ht')?.value || '').trim(),
                aceleracao: String(el('#fg_vei_acel')?.value || '').trim(),
                vel_max: String(el('#fg_vei_vel')?.value || '').trim(),
                pcc: numOrNull('#fg_vei_pcc'),
                carga: numOrNull('#fg_vei_carga'),
                mt: numOrNull('#fg_vei_mt'),
                ocp: String(el('#fg_vei_ocp')?.value || '').trim(),
                rd: String(el('#fg_vei_rd')?.value || '').trim(),
                distancia: String(el('#fg_vei_dist')?.value || '').trim(),
                custo: numOrNull('#fg_vei_custo'),
                pontos: String(el('#fg_vei_pontos')?.value || '').trim(),
                calado: String(el('#fg_vei_calado')?.value || '').trim(),
                estol: String(el('#fg_vei_estol')?.value || '').trim(),
                observacoes: String(el('#fg_vei_obs')?.value || '').trim(),
                custom: true,
                em_uso: false,
            });
        } else {
            const nome = String(el('#fg_mon_nome')?.value || '').trim();
            if (!nome) {
                Toast.error('Informe o nome da criatura');
                el('#fg_mon_nome')?.focus();
                return;
            }
            const st = Number(el('#fg_mon_st')?.value || 0) || 0;
            const ht = Number(el('#fg_mon_ht')?.value || 0) || 0;
            const tipo = String(el('#fg_mon_tipo')?.value || 'montaria');
            let iq = Number(el('#fg_mon_iq')?.value || 0) || 0;
            if (tipo === 'familiar' && iq < 6) iq = 6;
            const dano = danoPorSt(st);
            const pv = numOrNull('#fg_mon_pv') ?? st;
            const pf = numOrNull('#fg_mon_pf') ?? ht;
            addMontaria({
                slug: slugCustom(nome),
                nome,
                tipo,
                especie: String(el('#fg_mon_especie')?.value || '').trim(),
                st,
                dx: Number(el('#fg_mon_dx')?.value || 0) || 0,
                iq,
                ht,
                pv,
                pf,
                pv_atual: pv,
                pf_atual: pf,
                vontade: numOrNull('#fg_mon_vontade'),
                per: numOrNull('#fg_mon_per'),
                velocidade: numOrNull('#fg_mon_vel'),
                esquiva: numOrNull('#fg_mon_esquiva'),
                deslocamento: numOrNull('#fg_mon_desl'),
                mt: numOrNull('#fg_mon_mt'),
                peso_kg: numOrNull('#fg_mon_peso'),
                rd: Number(el('#fg_mon_rd')?.value || 0) || 0,
                gdp: String(el('#fg_mon_gdp')?.value || dano[0]).trim(),
                bal: String(el('#fg_mon_bal')?.value || dano[1]).trim(),
                custo: numOrNull('#fg_mon_custo'),
                pericias: String(el('#fg_mon_pericias')?.value || '').trim(),
                caracteristicas: String(el('#fg_mon_carac')?.value || '').trim(),
                pontos_criatura: tipo === 'familiar' ? numOrNull('#fg_mon_pts') : null,
                percentual: tipo === 'familiar' ? numOrNull('#fg_mon_pct') : null,
                frequencia: tipo === 'familiar' ? String(el('#fg_mon_freq')?.value || '') : '',
                modificador_pct: tipo === 'familiar' ? numOrNull('#fg_mon_mod') : null,
                custo_pontos: tipo === 'familiar' ? numOrNull('#fg_mon_custo_pts') : null,
                observacoes: String(el('#fg_mon_obs')?.value || '').trim(),
                custom: true,
                em_uso: false,
            });
        }
        el('#fg_comp_form_criar')?.reset();
        mostrarAba('criar');
        onChange();
        Toast.success('Item criado e adicionado à ficha');
    }

    async function carregarCatalogos() {
        try {
            const mont = await svc.catalogoMontarias();
            window.__gurpsMontariasCatalogo = Array.isArray(mont.itens) ? mont.itens : [];
        } catch (e) {
            console.warn('Catálogo de montarias', e);
            window.__gurpsMontariasCatalogo = [];
        }
        try {
            const vei = await svc.catalogoVeiculos();
            window.__gurpsVeiculosCatalogo = Array.isArray(vei.itens) ? vei.itens : [];
        } catch (e) {
            console.warn('Catálogo de veículos', e);
            window.__gurpsVeiculosCatalogo = [];
        }
    }

    let iniciado = false;

    function iniciar(opts) {
        if (opts && typeof opts.onChange === 'function') onChange = opts.onChange;
        if (iniciado) return;
        iniciado = true;
        el('#fg_montaria_add')?.addEventListener('click', () => abrirModal('montaria'));
        el('#fg_veiculo_add')?.addEventListener('click', () => abrirModal('veiculo'));
        el('#fg_comp_modal_fechar')?.addEventListener('click', fecharModal);
        el('#fg_comp_modal')?.addEventListener('click', (ev) => {
            if (ev.target === el('#fg_comp_modal')) fecharModal();
        });
        el('#fg_comp_modal_busca')?.addEventListener('input', renderCatalogo);
        el('#fg_comp_aba_catalogo')?.addEventListener('click', () => mostrarAba('catalogo'));
        el('#fg_comp_aba_criar')?.addEventListener('click', () => mostrarAba('criar'));
        el('#fg_mon_tipo')?.addEventListener('change', atualizarCamposFamiliar);
        ['#fg_mon_pts', '#fg_mon_pts_pj', '#fg_mon_pct', '#fg_mon_freq', '#fg_mon_mod'].forEach((sel) => {
            el(sel)?.addEventListener('input', recalcularCustoFamiliar);
            el(sel)?.addEventListener('change', recalcularCustoFamiliar);
        });
        el('#fg_mon_st')?.addEventListener('change', () => {
            const dano = danoPorSt(el('#fg_mon_st')?.value);
            if (el('#fg_mon_gdp') && !el('#fg_mon_gdp').value) el('#fg_mon_gdp').value = dano[0];
            if (el('#fg_mon_bal') && !el('#fg_mon_bal').value) el('#fg_mon_bal').value = dano[1];
            if (el('#fg_mon_pv') && !el('#fg_mon_pv').value) el('#fg_mon_pv').value = el('#fg_mon_st').value;
        });
        el('#fg_mon_ht')?.addEventListener('change', () => {
            if (el('#fg_mon_pf') && !el('#fg_mon_pf').value) el('#fg_mon_pf').value = el('#fg_mon_ht').value;
        });
        el('#fg_comp_form_criar')?.addEventListener('submit', (ev) => {
            ev.preventDefault();
            salvarCustom();
        });
        document.addEventListener('keydown', (ev) => {
            if (ev.key === 'Escape') fecharModal();
        });
        carregarCatalogos();
    }

    window.GurpsFichaCompanheiros = {
        iniciar,
        coletar() {
            return {
                montarias_familiares: coletarMontarias(),
                veiculos: coletarVeiculos(),
            };
        },
        preencher,
        fecharModal,
    };
})();

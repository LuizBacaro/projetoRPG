/**
 * Painel de Domínios HA-8h no dashboard Tormenta.
 */
(function (global) {
    function esc(s) {
        if (s == null) return '';
        return String(s)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function fill(sel, itens, vazio) {
        if (!sel) return;
        sel.innerHTML = `<option value="">${vazio}</option>`;
        (itens || []).forEach((item) => {
            const opt = document.createElement('option');
            opt.value = item.slug;
            opt.textContent = item.nome;
            sel.appendChild(opt);
        });
    }

    const svc = typeof global.TormentaDominioService === 'function'
        ? new global.TormentaDominioService()
        : null;
    let catalogo = { terrenos: [], cortes: [], popularidades: [], construcoes: [], acoes_turno: [], unidades: [] };
    let dominios = [];
    let construcoes = [];
    let editId = null;

    function renderConstrucoes() {
        const host = document.getElementById('t20domConstrucoes');
        if (!host) return;
        if (!construcoes.length) {
            host.innerHTML = '<p class="tormenta-cell-muted">Nenhuma construção.</p>';
            return;
        }
        host.innerHTML = construcoes
            .map((slug) => {
                const item = (catalogo.construcoes || []).find((c) => c.slug === slug);
                return `<div class="t20-camp-check">${esc((item && item.nome) || slug)} <button type="button" class="tormenta-btn" data-dom-const="${esc(slug)}">Remover</button></div>`;
            })
            .join('');
        host.querySelectorAll('[data-dom-const]').forEach((btn) => {
            btn.addEventListener('click', () => {
                construcoes = construcoes.filter((s) => s !== btn.getAttribute('data-dom-const'));
                renderConstrucoes();
            });
        });
    }

    function resetForm() {
        editId = null;
        construcoes = [];
        const id = document.getElementById('t20domId');
        const nome = document.getElementById('t20domNome');
        const reg = document.getElementById('t20domRegente');
        const nivel = document.getElementById('t20domNivel');
        const tes = document.getElementById('t20domTesouro');
        const fort = document.getElementById('t20domFortificacao');
        const mist = document.getElementById('t20domMistico');
        const rio = document.getElementById('t20domRio');
        const turno = document.getElementById('t20domTurno');
        const acao1 = document.getElementById('t20domAcao1');
        const acao2 = document.getElementById('t20domAcao2');
        const sucesso1 = document.getElementById('t20domAcaoSucesso1');
        const sucesso2 = document.getElementById('t20domAcaoSucesso2');
        const qtd = document.getElementById('t20domAcaoQtd');
        const salvar = document.getElementById('t20domSalvar');
        const cancelar = document.getElementById('t20domCancelar');
        if (id) id.value = '';
        if (nome) nome.value = '';
        if (reg) reg.value = '';
        if (nivel) nivel.value = '1';
        if (tes) tes.value = '0';
        if (fort) fort.value = '0';
        if (mist) mist.checked = false;
        if (rio) rio.checked = false;
        if (turno) turno.value = '';
        if (acao1) acao1.value = '';
        if (acao2) acao2.value = '';
        if (sucesso1) sucesso1.checked = false;
        if (sucesso2) sucesso2.checked = false;
        if (qtd) qtd.value = '1';
        if (salvar) salvar.textContent = 'Criar domínio';
        if (cancelar) cancelar.style.display = 'none';
        renderConstrucoes();
    }

    function renderLista() {
        const host = document.getElementById('t20domLista');
        if (!host) return;
        if (!dominios.length) {
            host.innerHTML = '<p class="tormenta-cell-muted">Nenhum domínio cadastrado.</p>';
            return;
        }
        host.innerHTML = dominios
            .map((d) => {
                const tropas = d.tropas && typeof d.tropas === 'object'
                    ? Object.entries(d.tropas).map(([k, v]) => `${k} ${v}`).join(', ')
                    : '';
                const ultimo = (d.turnos || []).slice(-1)[0];
                const turnoTxt = ultimo ? (ultimo.acoes || ultimo.nota || '') : '';
                return `<div class="t20-camp-item"><strong>${esc(d.nome)}</strong> · nível ${esc(d.nivel)} · ${esc(d.terreno)} · ${esc((d.construcoes || []).length)} construções
                    ${tropas ? `<div class="tormenta-cell-muted">Tropas: ${esc(tropas)}</div>` : ''}
                    ${turnoTxt ? `<div class="tormenta-cell-muted">Último turno: ${esc(turnoTxt)}</div>` : ''}
                    <div><button type="button" class="tormenta-btn" data-dom-edit="${d.id}">Editar</button></div></div>`;
            })
            .join('');
        host.querySelectorAll('[data-dom-edit]').forEach((btn) => {
            btn.addEventListener('click', () => editar(Number(btn.getAttribute('data-dom-edit'))));
        });
    }

    function editar(id) {
        const d = dominios.find((x) => Number(x.id) === id);
        if (!d) return;
        editId = id;
        const hid = document.getElementById('t20domId');
        if (hid) hid.value = String(id);
        const nome = document.getElementById('t20domNome');
        const reg = document.getElementById('t20domRegente');
        const terr = document.getElementById('t20domTerreno');
        const corte = document.getElementById('t20domCorte');
        const pop = document.getElementById('t20domPopularidade');
        const nivel = document.getElementById('t20domNivel');
        const tes = document.getElementById('t20domTesouro');
        const fort = document.getElementById('t20domFortificacao');
        const mist = document.getElementById('t20domMistico');
        const rio = document.getElementById('t20domRio');
        const salvar = document.getElementById('t20domSalvar');
        const cancelar = document.getElementById('t20domCancelar');
        if (nome) nome.value = d.nome || '';
        if (reg) reg.value = d.regente_nome || '';
        if (terr) terr.value = d.terreno || '';
        if (corte) corte.value = d.corte || 'inexistente';
        if (pop) pop.value = d.popularidade || 'tolerado';
        if (nivel) nivel.value = String(d.nivel || 1);
        if (tes) tes.value = String(d.tesouro_lo || 0);
        if (fort) fort.value = String(d.fortificacao || 0);
        if (mist) mist.checked = Boolean(d.mistico);
        if (rio) rio.checked = Boolean(d.rio_ou_mar);
        construcoes = Array.isArray(d.construcoes) ? d.construcoes.slice() : [];
        if (salvar) salvar.textContent = 'Salvar domínio';
        if (cancelar) cancelar.style.display = '';
        renderConstrucoes();
    }

    async function carregarCatalogo() {
        if (typeof global.TormentaRegrasService !== 'function') return;
        catalogo = await new global.TormentaRegrasService().obterCatalogoDominiosHa();
        fill(document.getElementById('t20domTerreno'), catalogo.terrenos, 'Selecione o terreno');
        fill(document.getElementById('t20domCorte'), catalogo.cortes, 'Corte');
        fill(document.getElementById('t20domPopularidade'), catalogo.popularidades, 'Popularidade');
        fill(document.getElementById('t20domConstrucao'), catalogo.construcoes, 'Escolha a construção');
        fill(document.getElementById('t20domAcao1'), catalogo.acoes_turno, 'Sem ação estruturada');
        fill(document.getElementById('t20domAcao2'), catalogo.acoes_turno, 'Sem segunda ação');
        fill(document.getElementById('t20domAcaoConstrucao'), catalogo.construcoes, 'Construção da ação');
        fill(document.getElementById('t20domAcaoUnidade'), catalogo.unidades, 'Unidade');
        const corte = document.getElementById('t20domCorte');
        const pop = document.getElementById('t20domPopularidade');
        if (corte && !corte.value) corte.value = 'inexistente';
        if (pop && !pop.value) pop.value = 'tolerado';
    }

    async function carregar() {
        if (!svc) return;
        try {
            await carregarCatalogo();
            dominios = await svc.listar();
            renderLista();
        } catch (e) {
            const host = document.getElementById('t20domLista');
            if (host) host.innerHTML = `<p class="tormenta-cell-muted">${esc(e.message || 'Erro ao carregar domínios')}</p>`;
        }
    }

    function payloadAtual() {
        const turno = ((document.getElementById('t20domTurno') || {}).value || '').trim();
        const body = {
            nome: ((document.getElementById('t20domNome') || {}).value || '').trim(),
            regente_nome: ((document.getElementById('t20domRegente') || {}).value || '').trim() || null,
            terreno: (document.getElementById('t20domTerreno') || {}).value || '',
            corte: (document.getElementById('t20domCorte') || {}).value || 'inexistente',
            popularidade: (document.getElementById('t20domPopularidade') || {}).value || 'tolerado',
            nivel: Number((document.getElementById('t20domNivel') || {}).value || 1),
            tesouro_lo: Number((document.getElementById('t20domTesouro') || {}).value || 0),
            fortificacao: Number((document.getElementById('t20domFortificacao') || {}).value || 0),
            mistico: Boolean((document.getElementById('t20domMistico') || {}).checked),
            rio_ou_mar: Boolean((document.getElementById('t20domRio') || {}).checked),
            construcoes,
        };
        const itens = [];
        const montar = (sel, sucessoSel) => {
            const acao = ((document.getElementById(sel) || {}).value || '').trim();
            if (!acao) return;
            const item = {
                acao,
                sucesso: Boolean((document.getElementById(sucessoSel) || {}).checked),
                construcao: (document.getElementById('t20domAcaoConstrucao') || {}).value || '',
                unidade: (document.getElementById('t20domAcaoUnidade') || {}).value || '',
                quantidade: Number((document.getElementById('t20domAcaoQtd') || {}).value || 1),
                ganho_lo: Number((document.getElementById('t20domAcaoQtd') || {}).value || 0),
            };
            itens.push(item);
        };
        montar('t20domAcao1', 't20domAcaoSucesso1');
        montar('t20domAcao2', 't20domAcaoSucesso2');
        if (turno || itens.length) {
            body.turno = { acoes: turno, nota: turno, itens };
        }
        return body;
    }

    document.addEventListener('DOMContentLoaded', () => {
        document.getElementById('t20domAddConstrucao')?.addEventListener('click', () => {
            const sel = document.getElementById('t20domConstrucao');
            const slug = sel && sel.value;
            if (!slug || construcoes.includes(slug)) return;
            construcoes.push(slug);
            renderConstrucoes();
        });
        document.getElementById('t20domCancelar')?.addEventListener('click', resetForm);
        document.getElementById('t20domForm')?.addEventListener('submit', async (ev) => {
            ev.preventDefault();
            if (!svc) return;
            const Toast = global.Toast;
            try {
                const body = payloadAtual();
                if (editId) await svc.atualizar(editId, body);
                else await svc.criar(body);
                if (Toast) Toast.success(editId ? 'Domínio atualizado.' : 'Domínio criado.');
                resetForm();
                await carregar();
            } catch (e) {
                if (Toast) Toast.error(e.message || 'Erro ao salvar domínio');
            }
        });
        resetForm();
    });

    global.__t20DashDominios = { carregar };
})(typeof window !== 'undefined' ? window : this);

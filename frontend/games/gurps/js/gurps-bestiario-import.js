/**
 * Importar criatura do GURPS 4e Bestiário 1 → ficha monstro.
 */
(function (global) {
    'use strict';

    const CLASSES = ['', 'Animal', 'Besta Mágica', 'Constructo', 'Dragão', 'Morto-vivo', 'Modelo'];

    function q(id) {
        return document.getElementById(id);
    }

    function esc(s) {
        if (s == null) return '';
        return String(s)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    let service = null;
    let onImported = null;
    let slugSelecionado = null;
    let detalheAtual = null;
    let debounceTimer = null;
    let total = 0;
    let basesCache = null;

    async function popularBases() {
        const sel = q('gurpsBestiarioBase');
        if (!sel || !service) return;
        if (!basesCache) {
            try {
                const data = await service.catalogoBestiario({ limit: 300 });
                basesCache = (data.itens || []).filter(
                    (item) => item.importavel && !item.modelo && item.classe !== 'Modelo'
                );
            } catch (_e) {
                basesCache = [];
            }
        }
        const atual = sel.value;
        sel.innerHTML = '';
        const humano = document.createElement('option');
        humano.value = 'humano_padrao';
        humano.textContent = 'Humano padrão (10 em tudo)';
        sel.appendChild(humano);
        basesCache.forEach((item) => {
            const opt = document.createElement('option');
            opt.value = item.slug;
            opt.textContent = item.nome;
            sel.appendChild(opt);
        });
        if (atual) sel.value = atual;
    }

    function preencherClasses() {
        const sel = q('gurpsBestiarioClasse');
        if (!sel || sel.options.length) return;
        CLASSES.forEach((c) => {
            const opt = document.createElement('option');
            opt.value = c;
            opt.textContent = c || 'Todas';
            sel.appendChild(opt);
        });
    }

    function atualizarContagem(visiveis) {
        const info = q('gurpsBestiarioPagerInfo');
        if (!info) return;
        if (!total) {
            info.textContent = '0 criaturas';
            return;
        }
        info.textContent =
            visiveis < total
                ? `${visiveis} de ${total}`
                : `${total} criatura${total === 1 ? '' : 's'}`;
    }

    function renderLista(itens) {
        const host = q('gurpsBestiarioLista');
        if (!host) return;
        if (!itens.length) {
            host.innerHTML = '<p class="gurps-bestiario-hint">Nenhuma criatura encontrada.</p>';
            return;
        }
        host.innerHTML = itens
            .map((item) => {
                const slug = esc(item.slug);
                const active = item.slug === slugSelecionado ? ' is-active' : '';
                const meta = `${esc(item.classe || '')}${item.pagina ? ` · p.${esc(item.pagina)}` : ''}`;
                return `<button type="button" class="gurps-bestiario-item${active}" data-slug="${slug}"><span class="gurps-bestiario-item-nome">${esc(item.nome)}</span><span class="gurps-bestiario-item-meta">${meta}</span></button>`;
            })
            .join('');
        host.querySelectorAll('.gurps-bestiario-item').forEach((btn) => {
            btn.addEventListener('click', () => selecionar(btn.getAttribute('data-slug')));
        });
    }

    function renderPreview(det) {
        const host = q('gurpsBestiarioPreview');
        const btn = q('gurpsBestiarioImportar');
        if (!host) return;
        if (!det) {
            host.innerHTML = '<p class="gurps-bestiario-hint">Selecione uma criatura para ver os atributos.</p>';
            if (btn) btn.disabled = true;
            return;
        }
        const ataques = Array.isArray(det.ataques) ? det.ataques : [];
        const atqHtml = ataques.length
            ? `<table class="gurps-bestiario-atq"><thead><tr><th>Ataque</th><th>NH</th><th>Dano</th></tr></thead><tbody>${ataques
                  .map(
                      (a) =>
                          `<tr><td>${esc(a.nome || '')}</td><td>${esc(a.nh ?? '—')}</td><td>${esc(a.dano || '—')}</td></tr>`
                  )
                  .join('')}</tbody></table>`
            : '<p class="gurps-bestiario-hint">Sem ataques catalogados.</p>';
        const modelo = Boolean(det.modelo) || det.classe === 'Modelo';
        const baseWrap = q('gurpsBestiarioBaseWrap');
        const baseSel = q('gurpsBestiarioBase');
        if (baseWrap) baseWrap.hidden = !modelo;
        if (baseSel && modelo) {
            void popularBases().then(() => {
                baseSel.value = det.base_padrao || 'humano_padrao';
            });
        }
        const mods = det.mods && typeof det.mods === 'object' ? det.mods : {};
        const modsTxt = Object.keys(mods)
            .map((k) => `${k.toUpperCase()} ${mods[k] > 0 ? '+' : ''}${mods[k]}`)
            .join(', ');
        host.innerHTML = `
            <h4 class="gurps-bestiario-prev-nome">${esc(det.nome)}</h4>
            <p class="gurps-bestiario-prev-meta">${esc(det.classe || '')}${det.pagina ? ` · p. ${esc(det.pagina)}` : ''}${det.pontos != null ? ` · ${esc(det.pontos)} pts` : ''}</p>
            ${
                modelo
                    ? `<p class="gurps-bestiario-aviso">Modelo: aplica os modificadores sobre a ficha base escolhida.</p>
            ${modsTxt ? `<p class="gurps-bestiario-prev-linha">${esc(modsTxt)}</p>` : ''}
            ${det.rd ? `<p class="gurps-bestiario-prev-linha">RD extra ${esc(det.rd)}</p>` : ''}`
                    : `<p class="gurps-bestiario-prev-linha">ST ${esc(det.st)} · DX ${esc(det.dx)} · IQ ${esc(det.iq)} · HT ${esc(det.ht)}</p>
            <p class="gurps-bestiario-prev-linha">PV ${esc(det.pv)} · PF ${esc(det.pf)} · VB ${esc(det.vb)} · Esq ${esc(det.esquiva)} · RD ${esc(det.rd ?? 0)}</p>
            ${atqHtml}`
            }
            ${det.nota ? `<p class="gurps-bestiario-hint">${esc(det.nota)}</p>` : ''}
        `;
        if (btn) btn.disabled = modelo ? det.importavel === false : det.importavel === false;
    }

    async function buscar() {
        const host = q('gurpsBestiarioLista');
        if (host) host.innerHTML = '<p class="gurps-bestiario-hint">Buscando…</p>';
        try {
            const data = await service.catalogoBestiario({
                q: q('gurpsBestiarioBusca')?.value?.trim() || undefined,
                classe: q('gurpsBestiarioClasse')?.value?.trim() || undefined,
                limit: 300,
            });
            const itens = Array.isArray(data?.itens) ? data.itens : [];
            total = Number(data?.total) || itens.length;
            atualizarContagem(itens.length);
            renderLista(itens);
        } catch (e) {
            total = 0;
            atualizarContagem(0);
            if (host) {
                host.innerHTML = `<p class="gurps-bestiario-hint">${esc(e.message || 'Erro na busca')}</p>`;
            }
        }
    }

    async function selecionar(slug) {
        slugSelecionado = slug;
        document.querySelectorAll('.gurps-bestiario-item').forEach((btn) => {
            btn.classList.toggle('is-active', btn.getAttribute('data-slug') === slug);
        });
        const prev = q('gurpsBestiarioPreview');
        if (prev) prev.innerHTML = '<p class="gurps-bestiario-hint">Carregando…</p>';
        try {
            detalheAtual = await service.obterBestiario(slug);
            renderPreview(detalheAtual);
        } catch (e) {
            detalheAtual = null;
            if (prev) prev.innerHTML = `<p class="gurps-bestiario-hint">${esc(e.message || 'Erro')}</p>`;
        }
    }

    async function importar() {
        if (!detalheAtual || detalheAtual.importavel === false) return;
        const btn = q('gurpsBestiarioImportar');
        if (btn) btn.disabled = true;
        try {
            const nome = q('gurpsBestiarioNome')?.value?.trim() || '';
            const modelo = Boolean(detalheAtual.modelo) || detalheAtual.classe === 'Modelo';
            const base = modelo ? q('gurpsBestiarioBase')?.value || detalheAtual.base_padrao : undefined;
            const criado = await service.importarBestiario(
                detalheAtual.slug,
                nome || undefined,
                base
            );
            if (typeof Toast !== 'undefined' && Toast.success) {
                Toast.success(`${criado.nome} entrou na mesa como monstro.`);
            }
            fechar();
            if (typeof onImported === 'function') await onImported(criado);
        } catch (e) {
            if (typeof Toast !== 'undefined' && Toast.error) Toast.error(e.message || 'Falha ao importar');
        } finally {
            if (btn) btn.disabled = !detalheAtual || detalheAtual.importavel === false;
        }
    }

    function abrir() {
        const dlg = q('gurpsDialogBestiario');
        if (!dlg) return;
        preencherClasses();
        slugSelecionado = null;
        detalheAtual = null;
        const nome = q('gurpsBestiarioNome');
        if (nome) nome.value = '';
        renderPreview(null);
        if (typeof dlg.showModal === 'function') dlg.showModal();
        else dlg.setAttribute('open', '');
        void buscar();
    }

    function fechar() {
        const dlg = q('gurpsDialogBestiario');
        if (!dlg) return;
        if (typeof dlg.close === 'function') dlg.close();
        else dlg.removeAttribute('open');
    }

    function init(opts) {
        service = opts?.service;
        onImported = opts?.onImported;
        if (!service) return;
        q('gurpsBtnBestiario')?.addEventListener('click', abrir);
        q('gurpsBestiarioFechar')?.addEventListener('click', fechar);
        q('gurpsBestiarioImportar')?.addEventListener('click', () => void importar());
        q('gurpsBestiarioBusca')?.addEventListener('input', () => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => void buscar(), 220);
        });
        q('gurpsBestiarioClasse')?.addEventListener('change', () => void buscar());
        q('gurpsDialogBestiario')?.addEventListener('cancel', (ev) => {
            ev.preventDefault();
            fechar();
        });
    }

    global.GurpsBestiarioImport = { init, abrir, fechar };
})(typeof window !== 'undefined' ? window : globalThis);

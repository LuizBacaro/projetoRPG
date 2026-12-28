/**
 * Importar criatura ou template Fantasy (Yrth) → ficha NPC.
 */
(function (global) {
    'use strict';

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
    let catalogo = { criaturas: [], templates: [] };
    let tipoAtual = 'criatura';
    let slugSelecionado = null;

    function itensAtuais() {
        return tipoAtual === 'template' ? catalogo.templates : catalogo.criaturas;
    }

    function itemPorSlug(slug) {
        return itensAtuais().find((x) => x.slug === slug) || null;
    }

    function renderLista() {
        const host = q('gurpsYrthLista');
        if (!host) return;
        const itens = itensAtuais();
        if (!itens.length) {
            host.innerHTML = '<p class="gurps-bestiario-hint">Nenhum item no catálogo.</p>';
            return;
        }
        host.innerHTML = itens
            .map((item) => {
                const slug = esc(item.slug);
                const active = item.slug === slugSelecionado ? ' is-active' : '';
                const meta =
                    tipoAtual === 'template'
                        ? `${esc(item.pontos || 0)} pts · p.${esc(item.pagina || '')}`
                        : `ST ${esc(item.st)} · RD ${esc(item.rd)} · p.${esc(item.pagina || '')}`;
                return `<button type="button" class="gurps-bestiario-item${active}" data-slug="${slug}"><span class="gurps-bestiario-item-nome">${esc(item.nome)}</span><span class="gurps-bestiario-item-meta">${meta}</span></button>`;
            })
            .join('');
        host.querySelectorAll('.gurps-bestiario-item').forEach((btn) => {
            btn.addEventListener('click', () => selecionar(btn.getAttribute('data-slug')));
        });
    }

    function renderPreview(item) {
        const host = q('gurpsYrthPreview');
        const btn = q('gurpsYrthImportar');
        if (!host) return;
        if (!item) {
            host.innerHTML = '<p class="gurps-bestiario-hint">Selecione um item para ver o resumo.</p>';
            if (btn) btn.disabled = true;
            return;
        }
        if (tipoAtual === 'template') {
            host.innerHTML = `<p><strong>${esc(item.nome)}</strong></p><p class="gurps-bestiario-hint">Cerca de ${esc(item.pontos)} pontos. Entra na mesa como NPC com o conceito preenchido.</p>`;
        } else {
            host.innerHTML = `<p><strong>${esc(item.nome)}</strong></p>
                <p>ST ${esc(item.st)} · DX ${esc(item.dx)} · IQ ${esc(item.iq)} · HT ${esc(item.ht)}</p>
                <p>RD ${esc(item.rd)} · Dano ${esc(item.dano || '—')} · Desl. ${esc(item.deslocamento)}</p>
                <p class="gurps-bestiario-hint">Importa como NPC com os atributos do catálogo.</p>`;
        }
        if (btn) btn.disabled = false;
    }

    function selecionar(slug) {
        slugSelecionado = slug;
        renderLista();
        renderPreview(itemPorSlug(slug));
    }

    async function carregar() {
        if (!service) return;
        const data = await service.catalogoFantasy();
        catalogo = {
            criaturas: Array.isArray(data.criaturas) ? data.criaturas : [],
            templates: Array.isArray(data.templates) ? data.templates : [],
        };
        slugSelecionado = null;
        renderLista();
        renderPreview(null);
    }

    async function importar() {
        if (!service || !slugSelecionado) return;
        const nome = (q('gurpsYrthNome')?.value || '').trim();
        const btn = q('gurpsYrthImportar');
        if (btn) btn.disabled = true;
        try {
            if (tipoAtual === 'template') {
                await service.importarFantasyTemplate(slugSelecionado, nome);
            } else {
                await service.importarFantasyCriatura(slugSelecionado, nome);
            }
            if (typeof onImported === 'function') onImported();
            fechar();
        } catch (e) {
            if (global.Toast) global.Toast.error(e.message || 'Erro ao importar');
            else alert(e.message || 'Erro ao importar');
        } finally {
            if (btn) btn.disabled = !slugSelecionado;
        }
    }

    function abrir() {
        const dlg = q('gurpsDialogYrth');
        if (!dlg) return;
        if (typeof dlg.showModal === 'function') dlg.showModal();
        else dlg.setAttribute('open', '');
        void carregar();
    }

    function fechar() {
        const dlg = q('gurpsDialogYrth');
        if (!dlg) return;
        if (typeof dlg.close === 'function') dlg.close();
        else dlg.removeAttribute('open');
    }

    function setTipo(tipo) {
        tipoAtual = tipo === 'template' ? 'template' : 'criatura';
        slugSelecionado = null;
        document.querySelectorAll('[data-yrth-tipo]').forEach((btn) => {
            btn.classList.toggle('active', btn.getAttribute('data-yrth-tipo') === tipoAtual);
        });
        const hint = q('gurpsYrthHint');
        if (hint) {
            hint.textContent =
                tipoAtual === 'template'
                    ? 'Templates de Yrth: cria um NPC com o conceito e o total de pontos.'
                    : 'Dragões de Yrth: importa os atributos do catálogo como NPC.';
        }
        renderLista();
        renderPreview(null);
    }

    function init(opts) {
        service = opts?.service;
        onImported = opts?.onImported;
        if (!service) return;
        q('gurpsBtnYrth')?.addEventListener('click', abrir);
        q('gurpsYrthFechar')?.addEventListener('click', fechar);
        q('gurpsYrthCancelar')?.addEventListener('click', fechar);
        q('gurpsYrthImportar')?.addEventListener('click', () => void importar());
        document.querySelectorAll('[data-yrth-tipo]').forEach((btn) => {
            btn.addEventListener('click', () => setTipo(btn.getAttribute('data-yrth-tipo')));
        });
        q('gurpsDialogYrth')?.addEventListener('cancel', (ev) => {
            ev.preventDefault();
            fechar();
        });
    }

    global.GurpsFantasyYrthImport = { init, abrir, fechar };
})(typeof window !== 'undefined' ? window : globalThis);

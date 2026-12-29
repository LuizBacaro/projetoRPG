/**
 * HA-6d/e, HA-8 — capangas, veículos e regras opcionais na ficha.
 */
(function () {
    function q(id) {
        return document.getElementById(id);
    }

    function suplementoAtivo() {
        if (typeof window.t20GetSuplementoFichaAtivo === 'function') {
            return (
                String(window.t20GetSuplementoFichaAtivo() || '')
                    .trim()
                    .toLowerCase() === 'herois_arton'
            );
        }
        return false;
    }

    function wrap() {
        return q('t20HaRestanteWrap');
    }

    function fillSelect(sel, itens, vazio) {
        if (!sel) return;
        const atual = sel.value;
        sel.innerHTML = `<option value="">${vazio}</option>`;
        (itens || []).forEach((item) => {
            const opt = document.createElement('option');
            opt.value = item.slug;
            opt.textContent = item.nome;
            sel.appendChild(opt);
        });
        if (atual && Array.from(sel.options).some((o) => o.value === atual)) {
            sel.value = atual;
        }
    }

    function classeAtual() {
        return ((q('f_classe_mb') && q('f_classe_mb').value) || '').trim().toLowerCase();
    }

    async function carregar() {
        if (!suplementoAtivo() || typeof TormentaRegrasService === 'undefined') return;
        const svc = new TormentaRegrasService();
        try {
            const [cap, vei, comp, opc, bases] = await Promise.all([
                svc.obterCapangas(),
                svc.obterVeiculos(),
                svc.obterComplicacoes(classeAtual()),
                svc.obterRegrasOpcionaisHa(),
                svc.obterBasesHa(),
            ]);
            fillSelect(q('t20HaCapanga'), cap.itens, '— sem capanga —');
            fillSelect(q('t20HaVeiculo'), vei.itens, '— sem veículo —');
            const complics = []
                .concat(comp.gerais || [])
                .concat(comp.por_classe || []);
            fillSelect(q('t20HaComplicacao'), complics, '— sem complicação —');
            fillSelect(q('t20HaFaixaEtaria'), opc.idades, '— idade livre —');
            fillSelect(q('t20HaPapel'), opc.papeis, '— sem papel —');
            fillSelect(q('t20HaPrato'), opc.pratos, '— sem prato —');
            fillSelect(q('t20HaBaseTipo'), bases.tipos, '— sem tipo —');
            fillSelect(q('t20HaBasePorte'), bases.portes, '— sem porte —');
            window.__t20HaCapangas = cap.itens || [];
            window.__t20HaVeiculos = vei.itens || [];
            window.__t20HaBases = bases;
            aplicarPendentes();
            renderComodos(window.__t20HaBasePendente || []);
            atualizarHints();
        } catch (e) {
            console.warn('[t20-ha-restante]', e);
        }
    }

    function atualizarHints() {
        const capHint = q('t20HaCapangaHint');
        const veiHint = q('t20HaVeiculoHint');
        const capSlug = q('t20HaCapanga') && q('t20HaCapanga').value;
        const veiSlug = q('t20HaVeiculo') && q('t20HaVeiculo').value;
        const cap = (window.__t20HaCapangas || []).find((x) => x.slug === capSlug);
        const vei = (window.__t20HaVeiculos || []).find((x) => x.slug === veiSlug);
        if (capHint) {
            capHint.textContent = cap
                ? `Iniciante: ${cap.iniciante}. Cada grupo conta como um parceiro.`
                : 'Capangas: posicione com ação completa; dano automático com ação padrão.';
        }
        if (veiHint) {
            veiHint.textContent = vei
                ? `${vei.tamanho}; ${vei.deslocamento}; Defesa ${vei.defesa}; ${vei.pv} PV.`
                : 'Pilotagem CD 15 em combate; conserto Ofício CD 15.';
        }
    }

    function aplicarVisibilidade() {
        const el = wrap();
        if (!el) return;
        const on = suplementoAtivo();
        el.hidden = !on;
        if (on) void carregar();
    }

    function lerPayload() {
        if (!suplementoAtivo()) return {};
        const cap = q('t20HaCapanga');
        const grau = q('t20HaCapangaGrau');
        const vei = q('t20HaVeiculo');
        const comp = q('t20HaComplicacao');
        const idade = q('t20HaFaixaEtaria');
        const papel = q('t20HaPapel');
        const obj = q('t20HaObjetivo');
        const prato = q('t20HaPrato');
        const baseNome = q('t20HaBaseNome');
        const baseTipo = q('t20HaBaseTipo');
        const basePorte = q('t20HaBasePorte');
        const baseSeg = q('t20HaBaseSeguranca');
        const comodos = lerComodos();
        const temBase = Boolean(
            (baseNome && baseNome.value.trim()) ||
                (baseTipo && baseTipo.value) ||
                (basePorte && basePorte.value) ||
                comodos.length
        );
        return {
            capangas: cap && cap.value
                ? { slug: cap.value, grau: (grau && grau.value) || 'iniciante' }
                : null,
            veiculo_slug: vei && vei.value ? vei.value : null,
            complicacao: comp && comp.value ? comp.value : null,
            faixa_etaria: idade && idade.value ? idade.value : null,
            papel_no_grupo: papel && papel.value ? papel.value : null,
            objetivo_heroico: obj && obj.value.trim() ? obj.value.trim() : null,
            prato_especial: prato && prato.value ? prato.value : null,
            base: temBase
                ? {
                      nome: (baseNome && baseNome.value.trim()) || '',
                      tipo_slug: (baseTipo && baseTipo.value) || '',
                      porte_slug: (basePorte && basePorte.value) || '',
                      seguranca: Number((baseSeg && baseSeg.value) || 0),
                      comodos,
                  }
                : null,
        };
    }

    function lerComodos() {
        const host = q('t20HaBaseComodos');
        if (!host) return [];
        return Array.from(host.querySelectorAll('[data-comodo]'))
            .map((row) => {
                const slug = (row.querySelector('[data-comodo-slug]') || {}).value || '';
                const mobs = Array.from(row.querySelectorAll('[data-mobilia]'))
                    .map((sel) => sel.value)
                    .filter(Boolean);
                return slug ? { slug, mobilias: mobs } : null;
            })
            .filter(Boolean);
    }

    function renderComodos(lista) {
        const host = q('t20HaBaseComodos');
        const cat = window.__t20HaBases || {};
        if (!host) return;
        host.innerHTML = '';
        (lista || []).forEach((item) => adicionarLinhaComodo(item));
        if (!(lista || []).length) {
            host.innerHTML = '<p class="t20-hint">Nenhum cômodo nesta base.</p>';
        }
        void cat;
    }

    function adicionarLinhaComodo(item) {
        const host = q('t20HaBaseComodos');
        const cat = window.__t20HaBases || {};
        if (!host) return;
        if (host.querySelector('.t20-hint') && !host.querySelector('[data-comodo]')) {
            host.innerHTML = '';
        }
        const row = document.createElement('div');
        row.setAttribute('data-comodo', '1');
        row.style.margin = '0.35rem 0';
        const selComodo = document.createElement('select');
        selComodo.className = 'tormenta-input';
        selComodo.setAttribute('data-comodo-slug', '1');
        fillSelect(selComodo, cat.comodos || [], '— cômodo —');
        if (item && item.slug) selComodo.value = item.slug;
        row.appendChild(selComodo);
        const limite = selComodo.value === 'sala_de_estar' ? 3 : 1;
        const atuais = (item && (item.mobilias || (item.mobilia_slug ? [item.mobilia_slug] : []))) || [];
        for (let i = 0; i < limite; i += 1) {
            const selMob = document.createElement('select');
            selMob.className = 'tormenta-input';
            selMob.setAttribute('data-mobilia', '1');
            fillSelect(selMob, cat.mobilias || [], '— sem mobília —');
            if (atuais[i]) selMob.value = atuais[i];
            row.appendChild(selMob);
        }
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'tormenta-btn';
        btn.textContent = 'Remover';
        btn.addEventListener('click', () => {
            row.remove();
            if (!host.querySelector('[data-comodo]')) {
                host.innerHTML = '<p class="t20-hint">Nenhum cômodo nesta base.</p>';
            }
        });
        row.appendChild(btn);
        selComodo.addEventListener('change', () => {
            const atuaisAgora = lerComodos();
            renderComodos(atuaisAgora);
        });
        host.appendChild(row);
    }

    function aplicarPendentes() {
        [
            't20HaCapanga',
            't20HaVeiculo',
            't20HaComplicacao',
            't20HaFaixaEtaria',
            't20HaPapel',
            't20HaPrato',
            't20HaBaseTipo',
            't20HaBasePorte',
        ].forEach((id) => {
            const sel = q(id);
            const val = sel && sel.dataset.pending;
            if (sel && val && Array.from(sel.options).some((o) => o.value === val)) {
                sel.value = val;
            }
        });
    }

    function aplicarDoJson(fj) {
        const j = fj && typeof fj === 'object' ? fj : {};
        const cap = q('t20HaCapanga');
        const grau = q('t20HaCapangaGrau');
        const vei = q('t20HaVeiculo');
        const comp = q('t20HaComplicacao');
        const idade = q('t20HaFaixaEtaria');
        const papel = q('t20HaPapel');
        const obj = q('t20HaObjetivo');
        const prato = q('t20HaPrato');
        if (cap) cap.dataset.pending = (j.capangas && j.capangas.slug) || '';
        if (grau) grau.value = (j.capangas && j.capangas.grau) || 'iniciante';
        if (vei) vei.dataset.pending = j.veiculo_slug || '';
        if (comp) comp.dataset.pending = j.complicacao || '';
        if (idade) idade.dataset.pending = j.faixa_etaria || '';
        if (papel) papel.dataset.pending = j.papel_no_grupo || '';
        if (obj) obj.value = j.objetivo_heroico || '';
        if (prato) prato.dataset.pending = j.prato_especial || '';
        const base = j.base && typeof j.base === 'object' ? j.base : {};
        const baseNome = q('t20HaBaseNome');
        const baseTipo = q('t20HaBaseTipo');
        const basePorte = q('t20HaBasePorte');
        const baseSeg = q('t20HaBaseSeguranca');
        if (baseNome) baseNome.value = base.nome || '';
        if (baseTipo) baseTipo.dataset.pending = base.tipo_slug || '';
        if (basePorte) basePorte.dataset.pending = base.porte_slug || '';
        if (baseSeg) baseSeg.value = base.seguranca != null ? String(base.seguranca) : '0';
        window.__t20HaBasePendente = Array.isArray(base.comodos) ? base.comodos : [];
        aplicarVisibilidade();
        window.setTimeout(() => {
            aplicarPendentes();
            atualizarHints();
        }, 250);
    }

    function bindOnce() {
        ['t20HaCapanga', 't20HaVeiculo'].forEach((id) => {
            const sel = q(id);
            if (sel && !sel.dataset.bound) {
                sel.dataset.bound = '1';
                sel.addEventListener('change', atualizarHints);
            }
        });
        const classe = q('f_classe_mb');
        if (classe && !classe.dataset.haRestanteBound) {
            classe.dataset.haRestanteBound = '1';
            classe.addEventListener('change', () => {
                if (suplementoAtivo()) void carregar();
            });
        }
        const addComodo = q('t20HaBaseAddComodo');
        if (addComodo && !addComodo.dataset.bound) {
            addComodo.dataset.bound = '1';
            addComodo.addEventListener('click', () => {
                const atuais = lerComodos();
                atuais.push({ slug: '', mobilias: [] });
                renderComodos(atuais);
            });
        }
        ['t20HaCritTipo', 't20HaCritLocal', 't20HaCritSev'].forEach((id) => {
            const el = q(id);
            if (el && !el.dataset.bound) {
                el.dataset.bound = '1';
                el.addEventListener('change', () => void consultarCritico());
            }
        });
    }

    async function consultarCritico() {
        const hint = q('t20HaCritHint');
        if (!hint || typeof TormentaRegrasService === 'undefined') return;
        const tipo = (q('t20HaCritTipo') && q('t20HaCritTipo').value) || 'corte';
        const local = (q('t20HaCritLocal') && q('t20HaCritLocal').value) || 'tronco';
        const sev = Number((q('t20HaCritSev') && q('t20HaCritSev').value) || 1);
        try {
            const data = await new TormentaRegrasService().consultarEfeitoCriticoHa(tipo, local, sev);
            hint.textContent = data.efeito || 'Sem efeito nesta faixa.';
        } catch (e) {
            hint.textContent = 'Não foi possível consultar o efeito crítico.';
        }
    }

    window.T20HaRestanteV13 = {
        aplicarVisibilidade,
        aplicarDoJson,
        lerPayload,
        bindOnce,
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => {
            bindOnce();
            aplicarVisibilidade();
        });
    } else {
        bindOnce();
        aplicarVisibilidade();
    }
})();

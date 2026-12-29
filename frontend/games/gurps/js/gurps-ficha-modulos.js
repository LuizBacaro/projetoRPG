/**
 * Módulos da ficha GURPS.
 * A ficha básica (Lite) permanece igual; cada suplemento liga só o que a mesa usa.
 *
 * Para incluir um livro novo (ex.: Supers):
 * 1. GurpsFichaModulos.registrar({ id, nome, descricao, padrao, marca })
 * 2. Marcar os blocos HTML com data-modulo="id"
 * 3. Se o módulo tiver lógica própria, carregar o script depois deste arquivo
 *    e antes de ficha-gurps.js.
 */
(function (global) {
    const MARCA_BASICA = {
        icone: '📋',
        titulo: 'Ficha GURPS',
        lead: 'Preencha na ordem: quem é o personagem, atributos, perícias e equipamento. Depois salve.',
        brand: 'GURPS',
        sub: 'Ficha de personagem',
        badge: 'GURPS',
        documento: 'Ficha de personagem — GURPS · Arena TTRPG',
        dashboard: 'dashboard.html',
    };

    const CATALOGO = [];

    const ativos = new Set();

    function registrar(item) {
        if (!item || !item.id) return;
        const id = String(item.id).trim();
        if (!id) return;
        const entrada = { ...item, id };
        const idx = CATALOGO.findIndex((atual) => atual.id === id);
        if (idx >= 0) CATALOGO[idx] = { ...CATALOGO[idx], ...entrada };
        else CATALOGO.push(entrada);
        const lista = document.getElementById('fg_modulos_lista');
        if (lista && lista.dataset.bound === '1') {
            renderLista();
            aplicarNaFicha();
        }
    }

    function catalogoDisponivel() {
        return CATALOGO.filter((item) => item.disponivel !== false);
    }

    function idsValidos(lista) {
        const permitidos = new Set(catalogoDisponivel().map((item) => item.id));
        return (Array.isArray(lista) ? lista : [])
            .map((id) => String(id || '').trim())
            .filter((id) => permitidos.has(id));
    }

    function marcaAtiva() {
        const comMarca = catalogoDisponivel().filter((item) => ativos.has(item.id) && item.marca);
        if (!comMarca.length) return { ...MARCA_BASICA };
        return { ...MARCA_BASICA, ...comMarca[comMarca.length - 1].marca };
    }

    function aplicarNaFicha() {
        document.querySelectorAll('[data-modulo]').forEach((bloco) => {
            const id = bloco.getAttribute('data-modulo');
            bloco.hidden = !ativos.has(id);
        });
        const ambientacao = document.getElementById('fg_ambientacao');
        if (ambientacao) ambientacao.value = ativos.has('fantasy') ? 'fantasy' : 'generico';
        document.querySelectorAll('#fg_modulos_lista input[data-modulo-id]').forEach((inp) => {
            inp.checked = ativos.has(inp.getAttribute('data-modulo-id'));
        });
        const chips = document.getElementById('fg_modulos_ativos');
        if (chips) {
            const nomes = catalogoDisponivel()
                .filter((item) => ativos.has(item.id))
                .map((item) => item.nome);
            chips.textContent = nomes.length ? nomes.join(' · ') : 'Só a ficha básica';
        }
        catalogoDisponivel().forEach((item) => {
            if (typeof item.aoAlterar === 'function') item.aoAlterar(ativos.has(item.id));
        });
    }

    function renderLista() {
        const lista = document.getElementById('fg_modulos_lista');
        if (!lista) return;
        lista.innerHTML = '';
        catalogoDisponivel().forEach((item) => {
            const label = document.createElement('label');
            label.className = 'ficha-modulo-chip';
            const inp = document.createElement('input');
            inp.type = 'checkbox';
            inp.setAttribute('data-modulo-id', item.id);
            inp.checked = ativos.has(item.id);
            const texto = document.createElement('span');
            const nome = document.createElement('strong');
            nome.textContent = item.nome || item.id;
            const desc = document.createElement('small');
            desc.textContent = item.descricao || '';
            texto.appendChild(nome);
            texto.appendChild(desc);
            label.appendChild(inp);
            label.appendChild(texto);
            lista.appendChild(label);
        });
    }

    function avisarMudanca() {
        document.dispatchEvent(new CustomEvent('gurps-ficha-modulos-change', {
            detail: { modulos: listar() },
        }));
    }

    function definir(lista, opts) {
        ativos.clear();
        idsValidos(lista).forEach((id) => ativos.add(id));
        aplicarNaFicha();
        if (!opts || opts.silencioso !== true) avisarMudanca();
    }

    function ligar(id, ligado) {
        if (!catalogoDisponivel().some((item) => item.id === id)) return;
        if (ligado) ativos.add(id);
        else ativos.delete(id);
        aplicarNaFicha();
        avisarMudanca();
    }

    function listar() {
        return catalogoDisponivel()
            .map((item) => item.id)
            .filter((id) => ativos.has(id));
    }

    function estaAtivo(id) {
        return ativos.has(id);
    }

    function padrao(opts) {
        const ctx = opts || {};
        if (Array.isArray(ctx.salvos)) return idsValidos(ctx.salvos);
        return catalogoDisponivel()
            .filter((item) => typeof item.padrao === 'function' && item.padrao(ctx))
            .map((item) => item.id);
    }

    function iniciarUi() {
        renderLista();
        const lista = document.getElementById('fg_modulos_lista');
        if (!lista || lista.dataset.bound === '1') return;
        lista.dataset.bound = '1';
        lista.addEventListener('change', (ev) => {
            const inp = ev.target;
            if (!(inp instanceof HTMLInputElement) || !inp.dataset.moduloId) return;
            ligar(inp.dataset.moduloId, inp.checked);
        });
    }

    registrar({
        id: 'magia',
        nome: 'Magia',
        descricao: 'Lista de magias e custo em pontos.',
        padrao: (ctx) => Boolean(ctx.fantasy || ctx.temMagias),
    });
    registrar({
        id: 'supers',
        nome: 'Supers',
        descricao: 'Super-vantagens e origem do meta-humano.',
        padrao: (ctx) => Boolean(ctx.supers),
    });
    registrar({
        id: 'fantasy',
        nome: 'Fantasy (Yrth)',
        descricao: 'Modelos raciais 4E e raças de Yrth.',
        padrao: (ctx) => Boolean(ctx.fantasy),
        marca: {
            icone: '🏰',
            titulo: 'Ficha GURPS Fantasy',
            lead: 'Escolha a raça de Yrth, aplique os atributos e salve a ficha.',
            brand: 'GURPS Fantasy',
            sub: 'Yrth · ficha de personagem',
            badge: 'GURPS Fantasy',
            documento: 'Ficha de personagem — GURPS Fantasy · Arena TTRPG',
            dashboard: 'dashboard.html',
        },
    });

    global.GurpsFichaModulos = {
        catalogo: catalogoDisponivel,
        registrar,
        definir,
        ligar,
        listar,
        estaAtivo,
        padrao,
        marcaAtiva,
        aplicarNaFicha,
        iniciarUi,
    };
})(typeof window !== 'undefined' ? window : this);

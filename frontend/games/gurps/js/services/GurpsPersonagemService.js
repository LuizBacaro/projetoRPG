/**
 * Cliente API — personagens GURPS (`/api/v1/gurps/personagens`).
 */
class GurpsPersonagemService {
    _url(path = '') {
        return window.getApiUrl('/gurps/personagens' + path);
    }

    _headers(json = true) {
        const headers = {};
        if (json) headers['Content-Type'] = 'application/json';
        const token = AuthService.getToken();
        if (token) headers.Authorization = `Bearer ${token}`;
        return headers;
    }

    async _handleResponse(res, fallbackMessage) {
        if (res.status === 401) {
            if (typeof AuthService.logout === 'function') AuthService.logout();
            throw new Error('Sessão expirada. Faça login novamente.');
        }
        if (!res.ok) {
            const e = await res.json().catch(() => ({}));
            let d = e.detail;
            if (Array.isArray(d)) {
                d = d
                    .map((x) => (typeof x === 'string' ? x : x.msg || JSON.stringify(x)))
                    .join('; ');
            } else if (d && typeof d === 'object') {
                d = JSON.stringify(d);
            }
            throw new Error(typeof d === 'string' && d ? d : fallbackMessage);
        }
        if (res.status === 204) return null;
        return res.json();
    }

    async listar(params = {}) {
        const q = new URLSearchParams();
        if (params.tipo) q.set('tipo', params.tipo);
        if (params.meus) q.set('meus', 'true');
        if (params.skip != null) q.set('skip', String(params.skip));
        if (params.limit != null) q.set('limit', String(params.limit));
        const qs = q.toString();
        const res = await fetch(this._url(qs ? `?${qs}` : ''), { headers: this._headers(false) });
        return this._handleResponse(res, 'Erro ao listar personagens');
    }

    async obter(id) {
        const res = await fetch(this._url(`/${id}`), { headers: this._headers(false) });
        return this._handleResponse(res, 'Erro ao carregar personagem');
    }

    async criar(payload) {
        const res = await fetch(this._url(''), {
            method: 'POST',
            headers: this._headers(true),
            body: JSON.stringify(payload),
        });
        return this._handleResponse(res, 'Erro ao criar personagem');
    }

    async atualizar(id, payload) {
        const res = await fetch(this._url(`/${id}`), {
            method: 'PATCH',
            headers: this._headers(true),
            body: JSON.stringify(payload),
        });
        return this._handleResponse(res, 'Erro ao salvar personagem');
    }

    /** Upload de retrato (multipart). */
    async enviarFoto(id, file) {
        const fd = new FormData();
        fd.append('foto', file);
        const headers = {};
        const token = AuthService.getToken();
        if (token) headers.Authorization = `Bearer ${token}`;
        const res = await fetch(this._url(`/${id}/foto`), {
            method: 'POST',
            headers,
            body: fd,
        });
        return this._handleResponse(res, 'Erro ao enviar retrato');
    }

    /** Catálogo Lite (JSON) para autocomplete de perícias / vantagens / desvantagens na ficha. */
    async catalogoLiteFicha() {
        const res = await fetch(this._url('/catalogo/lite-ficha'), { headers: this._headers(false) });
        return this._handleResponse(res, 'Erro ao carregar catálogo Lite');
    }

    async catalogoMagias() {
        const res = await fetch(this._url('/catalogo/magias'), { headers: this._headers(false) });
        return this._handleResponse(res, 'Erro ao carregar grimório');
    }

    async catalogoEquipamentos() {
        const res = await fetch(this._url('/catalogo/equipamentos'), { headers: this._headers(false) });
        return this._handleResponse(res, 'Erro ao carregar equipamentos');
    }

    async catalogoMontarias() {
        const res = await fetch(this._url('/catalogo/montarias'), { headers: this._headers(false) });
        return this._handleResponse(res, 'Erro ao carregar montarias');
    }

    async catalogoVeiculos() {
        const res = await fetch(this._url('/catalogo/veiculos'), { headers: this._headers(false) });
        return this._handleResponse(res, 'Erro ao carregar veículos');
    }

    async catalogoFantasy() {
        const res = await fetch(this._url('/catalogo/fantasy'), { headers: this._headers(false) });
        return this._handleResponse(res, 'Erro ao carregar catálogo Fantasy');
    }

    async catalogoSupers() {
        const res = await fetch(this._url('/catalogo/supers'), { headers: this._headers(false) });
        return this._handleResponse(res, 'Erro ao carregar catálogo Supers');
    }

    async catalogoBestiario(params = {}) {
        const q = new URLSearchParams();
        if (params.q) q.set('q', params.q);
        if (params.classe) q.set('classe', params.classe);
        if (params.skip != null) q.set('skip', String(params.skip));
        if (params.limit != null) q.set('limit', String(params.limit));
        const qs = q.toString();
        const res = await fetch(this._url('/catalogo/bestiario' + (qs ? `?${qs}` : '')), {
            headers: this._headers(false),
            cache: 'no-store',
        });
        return this._handleResponse(res, 'Erro ao carregar bestiário');
    }

    async obterBestiario(slug) {
        const s = encodeURIComponent(String(slug || '').trim());
        const res = await fetch(this._url(`/catalogo/bestiario/${s}`), {
            headers: this._headers(false),
            cache: 'no-store',
        });
        return this._handleResponse(res, 'Criatura não encontrada no bestiário');
    }

    async importarBestiario(slug, nome, baseSlug) {
        const body = { slug: String(slug || '').trim() };
        if (nome) body.nome = String(nome).trim();
        if (baseSlug) body.base_slug = String(baseSlug).trim();
        const res = await fetch(this._url('/importar-bestiario'), {
            method: 'POST',
            headers: this._headers(true),
            body: JSON.stringify(body),
        });
        return this._handleResponse(res, 'Erro ao importar criatura');
    }

    async importarFantasyCriatura(slug, nome) {
        const body = { slug: String(slug || '').trim() };
        if (nome) body.nome = String(nome).trim();
        const res = await fetch(this._url('/importar-fantasy-criatura'), {
            method: 'POST',
            headers: this._headers(true),
            body: JSON.stringify(body),
        });
        return this._handleResponse(res, 'Erro ao importar criatura de Yrth');
    }

    async importarFantasyTemplate(slug, nome) {
        const body = { slug: String(slug || '').trim() };
        if (nome) body.nome = String(nome).trim();
        const res = await fetch(this._url('/importar-fantasy-template'), {
            method: 'POST',
            headers: this._headers(true),
            body: JSON.stringify(body),
        });
        return this._handleResponse(res, 'Erro ao importar template de Yrth');
    }
}

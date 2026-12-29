class TormentaDominioService {
    _url(path = '') {
        return window.getApiUrl('/tormenta/dominios' + path);
    }

    _headers(json = true) {
        const headers = {};
        if (json) headers['Content-Type'] = 'application/json';
        if (typeof AuthService !== 'undefined') {
            const token = AuthService.getToken();
            if (token) headers.Authorization = `Bearer ${token}`;
        }
        return headers;
    }

    async _handleResponse(res, fallbackMessage) {
        if (res.status === 401) {
            if (typeof AuthService !== 'undefined' && typeof AuthService.logout === 'function') {
                AuthService.logout();
            }
            throw new Error('Token inválido ou expirado. Faça login novamente.');
        }
        if (!res.ok) {
            const e = await res.json().catch(() => ({}));
            throw new Error(e.detail || fallbackMessage);
        }
        if (res.status === 204) return null;
        return res.json();
    }

    async listar() {
        const res = await fetch(this._url(), {
            headers: this._headers(false),
            cache: 'no-store',
        });
        return this._handleResponse(res, 'Erro ao carregar domínios');
    }

    async criar(payload) {
        const res = await fetch(this._url(), {
            method: 'POST',
            headers: this._headers(true),
            body: JSON.stringify(payload),
        });
        return this._handleResponse(res, 'Erro ao criar domínio');
    }

    async atualizar(id, payload) {
        const res = await fetch(this._url(`/${id}`), {
            method: 'PATCH',
            headers: this._headers(true),
            body: JSON.stringify(payload),
        });
        return this._handleResponse(res, 'Erro ao atualizar domínio');
    }
}

window.TormentaDominioService = TormentaDominioService;

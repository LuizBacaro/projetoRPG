/**
 * Descanso (PV/PM) e ferimentos 0 PV — ficha Tormenta 20 v1.3.
 */
(function () {
    const ESTADOS = {
        ok: '',
        sangrando: 'Sangrando',
        estavel: 'Estável (0 PV)',
        inconsciente: 'Inconsciente',
        morto: 'Morto',
    };

    function personagemId() {
        const q = new URLSearchParams(window.location.search);
        const raw = q.get('id') || q.get('personagem_id');
        const n = Number(raw);
        return Number.isFinite(n) && n > 0 ? n : null;
    }

    function ferimentosDe(p) {
        const fj = (p && p.ficha_json) || {};
        const fer = fj.ferimentos_v13 || {};
        return {
            sangrando: Boolean(fer.sangrando),
            estavel: Boolean(fer.estavel),
            morto: Boolean(fer.morto),
        };
    }

    function estadoDe(p) {
        if (!p) return 'ok';
        const fer = ferimentosDe(p);
        const pv = Number(p.pv_atual);
        const pvMax = Number(p.pv_max) || 0;
        const metade = Math.floor(Math.max(0, pvMax) / 2);
        const limiar = Math.min(-10, -metade);
        if (fer.morto || (Number.isFinite(pv) && pv <= limiar)) return 'morto';
        if (Number.isFinite(pv) && pv >= 1) return 'ok';
        if (fer.sangrando) return 'sangrando';
        if (fer.estavel) return 'estavel';
        return Number.isFinite(pv) && pv <= 0 ? 'inconsciente' : 'ok';
    }

    function aplicarNaFicha(p) {
        window.__t20LastPersonagemPayload = p;
        if (typeof window.t20WritePairSlash === 'function') {
            window.t20WritePairSlash('fichaPv', p.pv_atual, p.pv_max);
            window.t20WritePairSlash('fichaPm', p.pa_atual, p.pa_max);
        } else {
            const pv = document.getElementById('fichaPv');
            const pm = document.getElementById('fichaPm');
            if (pv) pv.textContent = `${p.pv_atual} / ${p.pv_max}`;
            if (pm) pm.textContent = `${p.pa_atual} / ${p.pa_max}`;
        }
        renderEstado(p);
        if (window.T20SyncFichaArena && typeof window.T20SyncFichaArena.publicar === 'function') {
            window.T20SyncFichaArena.publicar({
                id: p.id,
                pv_atual: p.pv_atual,
                pv_max: p.pv_max,
                pa_atual: p.pa_atual,
                pa_max: p.pa_max,
            });
        }
    }

    function renderEstado(p) {
        const badge = document.getElementById('t20EstadoVitalBadge');
        const btnSang = document.getElementById('t20BtnTesteSangramento');
        const btnEst = document.getElementById('t20BtnEstabilizar');
        const estado = estadoDe(p);
        if (badge) {
            const rotulo = ESTADOS[estado] || '';
            badge.hidden = !rotulo;
            badge.textContent = rotulo;
            badge.dataset.estado = estado;
        }
        if (btnSang) btnSang.hidden = estado !== 'sangrando';
        if (btnEst) btnEst.hidden = estado !== 'sangrando';
        const pvBox = document.querySelector('.ficha-pv-box');
        if (pvBox) pvBox.dataset.estadoVital = estado;
    }

    function abrirModal(aberto) {
        const modal = document.getElementById('modalDescansoTormenta');
        if (!modal) return;
        modal.classList.toggle('is-open', aberto);
        modal.setAttribute('aria-hidden', aberto ? 'false' : 'true');
    }

    async function comServico(fn) {
        const id = personagemId();
        if (!id) throw new Error('Salve a ficha antes desta ação.');
        const svc = new TormentaPersonagemService();
        return fn(svc, id);
    }

    function toastOk(msg) {
        if (typeof Toast !== 'undefined' && Toast.success) Toast.success(msg);
    }

    function toastErr(msg) {
        if (typeof Toast !== 'undefined' && Toast.error) Toast.error(msg);
        else window.alert(msg);
    }

    async function confirmarDescanso() {
        const sel = document.getElementById('t20DescansoQualidade');
        const qualidade = (sel && sel.value) || 'normal';
        try {
            const res = await comServico((svc, id) => svc.descansar(id, qualidade));
            aplicarNaFicha(res.personagem);
            abrirModal(false);
            toastOk(
                `Descanso ${qualidade}: +${res.pv_recuperados} PV e +${res.pa_recuperados} PM.`
            );
        } catch (e) {
            toastErr(e.message || 'Não foi possível descansar.');
        }
    }

    async function testeSangramento() {
        try {
            const res = await comServico((svc, id) => svc.testeSangramento(id));
            aplicarNaFicha(res.personagem);
            const t = res.teste || {};
            if (t.sucesso) toastOk(`Estabilizou (Constituição ${t.total} vs CD 15).`);
            else toastErr(`Sangramento: ${t.total} vs CD 15, perdeu ${t.dano_sangramento} PV.`);
        } catch (e) {
            toastErr(e.message || 'Falha no teste de sangramento.');
        }
    }

    async function estabilizar() {
        try {
            const res = await comServico((svc, id) => svc.estabilizar(id));
            aplicarNaFicha(res.personagem);
            const t = res.teste || {};
            if (t.sucesso) toastOk(`Cura estabilizou (${t.total} vs CD 15).`);
            else toastErr(`Cura falhou (${t.total} vs CD 15).`);
        } catch (e) {
            toastErr(e.message || 'Não foi possível estabilizar.');
        }
    }

    function bind() {
        document.getElementById('t20BtnDescanso')?.addEventListener('click', () => abrirModal(true));
        document.getElementById('t20BtnDescansoCancelar')?.addEventListener('click', () => abrirModal(false));
        document.getElementById('t20BtnDescansoConfirmar')?.addEventListener('click', confirmarDescanso);
        document.getElementById('t20BtnTesteSangramento')?.addEventListener('click', testeSangramento);
        document.getElementById('t20BtnEstabilizar')?.addEventListener('click', estabilizar);
        document.getElementById('modalDescansoTormenta')?.addEventListener('click', (ev) => {
            if (ev.target && ev.target.id === 'modalDescansoTormenta') abrirModal(false);
        });
        const last = window.__t20LastPersonagemPayload;
        if (last) renderEstado(last);
    }

    window.T20DescansoFerimentos = { renderEstado, aplicarNaFicha, estadoDe };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', bind);
    } else {
        bind();
    }
})();

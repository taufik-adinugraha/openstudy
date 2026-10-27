"""Poisson regression with unit fixed effects and per-stack year effects, fitted by the conditional (multinomial)
likelihood, which gives exactly the Poisson fixed-effects estimates of the slopes (Hausman, Hall and Griliches 1984)
with the unit effects profiled out. Used by check PR-5 (place_pr5.py).

A "stack" is a balanced panel: Y[u, t] counts, X[u, t, k] regressors, w[u] frequency weights. Year effects are free
within each stack (the first year of each stack is the reference). Units whose counts are all zero carry no
information and are dropped by the likelihood itself.
"""
from __future__ import annotations

import numpy as np


def _stack_terms(Y, X, w, beta, gam):
    eta = X @ beta + gam[None, :]
    eta -= eta.max(axis=1, keepdims=True)
    e = np.exp(eta)
    p = e / e.sum(axis=1, keepdims=True)
    tot = Y.sum(axis=1)
    wy = w * tot
    resid = Y - tot[:, None] * p
    ll = float(np.sum(w[:, None] * Y * np.log(np.where(Y > 0, p, 1.0))))
    g_b = np.einsum("u,ut,utk->k", w, resid, X)
    g_g = (w[:, None] * resid).sum(axis=0)
    xbar = np.einsum("ut,utk->uk", p, X)
    h_bb = np.einsum("u,ut,utk,utl->kl", wy, p, X, X) - np.einsum("u,uk,ul->kl", wy, xbar, xbar)
    h_bg = np.einsum("u,ut,utk->kt", wy, p, X) - np.einsum("u,ut,uk->kt", wy, p, xbar)
    h_gg = np.diag((wy[:, None] * p).sum(axis=0)) - np.einsum("u,ut,uv->tv", wy, p, p)
    return ll, g_b, g_g, h_bb, h_bg, h_gg


def fit(stacks: list[tuple[np.ndarray, np.ndarray, np.ndarray]], k: int, beta0=None, gams0=None,
        tol: float = 1e-10, maxit: int = 100) -> dict:
    """stacks: list of (Y [n,T], X [n,T,k], w [n]). Returns beta, year effects, log-likelihood, iterations."""
    beta = np.zeros(k) if beta0 is None else beta0.copy()
    gams = [np.zeros(Y.shape[1]) for Y, _, _ in stacks] if gams0 is None else [g.copy() for g in gams0]
    # drop all-zero units once (they contribute nothing)
    stacks = [(Y[Y.sum(1) > 0], X[Y.sum(1) > 0], w[Y.sum(1) > 0]) for Y, X, w in stacks]
    dims = [Y.shape[1] - 1 for Y, _, _ in stacks]
    n = k + sum(dims)

    def assemble(beta, gams):
        ll, g, H = 0.0, np.zeros(n), np.zeros((n, n))
        g_b_tot, h_bb_tot = np.zeros(k), np.zeros((k, k))
        off = k
        for (Y, X, w), gam, d in zip(stacks, gams, dims):
            if len(Y) == 0:
                off += d
                continue
            l, g_b, g_g, h_bb, h_bg, h_gg = _stack_terms(Y, X, w, beta, gam)
            ll += l
            g_b_tot += g_b
            h_bb_tot += h_bb
            g[off:off + d] = g_g[1:]
            H[:k, off:off + d] = h_bg[:, 1:]
            H[off:off + d, :k] = h_bg[:, 1:].T
            H[off:off + d, off:off + d] = h_gg[1:, 1:]
            off += d
        g[:k] = g_b_tot
        H[:k, :k] = h_bb_tot
        return ll, g, H          # H is the information (minus the Hessian)

    def unpack(theta):
        b = theta[:k]
        out, off = [], k
        for d in dims:
            out.append(np.r_[0.0, theta[off:off + d]])
            off += d
        return b, out

    theta = np.r_[beta, np.concatenate([gm[1:] for gm in gams]) if dims else []]
    ll, g, H = assemble(*unpack(theta))
    it = 0
    for it in range(1, maxit + 1):
        try:
            step = np.linalg.solve(H + 1e-12 * np.eye(n), g)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(H, g, rcond=None)[0]
        t = 1.0
        while True:
            cand = theta + t * step
            ll_new, g_new, H_new = assemble(*unpack(cand))
            if ll_new >= ll - 1e-12 or t < 1e-6:
                break
            t /= 2
        done = abs(ll_new - ll) < tol * (1 + abs(ll)) and np.max(np.abs(t * step)) < 1e-8
        theta, ll, g, H = cand, ll_new, g_new, H_new
        if done:
            break
    b, gm = unpack(theta)
    return {"beta": b, "gammas": gm, "loglik": ll, "iterations": it, "info": H}

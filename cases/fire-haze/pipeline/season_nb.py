"""A small negative-binomial (NB2, log link) fitter with cell fixed effects, for PR-1.

    log mu_i = a[cell_i] + beta[dcbin_i] + delta[month_i] + gamma * ffmc_i      (beta[0] = delta[0] = 0)
    Var(y_i) = mu_i + alpha * mu_i^2

Fitted by Fisher scoring on (a, theta) jointly, eliminating the diagonal cell block (Schur complement), with the
dispersion alpha re-estimated by maximum likelihood between steps. Every sum the Fisher information needs is a grouped
sum (by dcbin x month, by cell x dcbin, by cell x month), so nothing of size n x p is ever formed, which keeps a refit
fast enough for a 2,000-resample bootstrap. Row weights w carry bootstrap multiplicities (1 for the plain fit).
Cells whose weighted training detections are zero have no finite effect; they are dropped (flag `ok` in the result).
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import gammaln

NB_BINS = 5          # DC bins
NM = 12              # months
P = (NB_BINS - 1) + (NM - 1) + 1


def dc_bin(dc):
    """<200, 200-300, 300-400, 400-500, >=500 -> 0..4 (lower edges inclusive)."""
    return np.digitize(np.asarray(dc, float), [200.0, 300.0, 400.0, 500.0]).astype(np.int8)


def _eta_theta(theta, b, m, f):
    beta = np.r_[0.0, theta[: NB_BINS - 1]]
    delta = np.r_[0.0, theta[NB_BINS - 1: NB_BINS - 1 + NM - 1]]
    return beta[b] + delta[m] + theta[-1] * f


def loglik(y, mu, w, alpha):
    r = 1.0 / alpha
    ll = -r * np.log1p(alpha * mu)
    nz = y > 0
    yn, mun = y[nz], mu[nz]
    ll_nz = (gammaln(yn + r) - gammaln(r) - gammaln(yn + 1.0) + yn * np.log(alpha * mun / (1.0 + alpha * mun)))
    return float(np.sum(w * ll) + np.sum(w[nz] * ll_nz))


def _alpha_mle(y, mu, w, a0):
    res = minimize_scalar(lambda la: -loglik(y, mu, w, np.exp(la)), bounds=(np.log(1e-4), np.log(1e4)),
                          method="bounded", options={"xatol": 1e-4})
    return float(np.exp(res.x))


def fit(y, c, b, m, f, w, K, init=None, tol=1e-7, max_iter=200, alpha_mode="every"):
    """y, c (cell index 0..K-1), b (dc bin), m (month 0..11), f (ffmc), w (weights). Returns a dict.

    alpha_mode "every": alpha re-estimated after every Fisher step (the plain fit); "end": the mean model is
    converged at the starting alpha, alpha is re-estimated once, and the mean model re-converged (bootstrap refits,
    warm-started from the plain fit).
    """
    phase = 0
    y = y.astype(float)
    w = w.astype(float)
    sy = np.bincount(c, weights=w * y, minlength=K)
    sw = np.bincount(c, weights=w, minlength=K)
    ok = sy > 0
    keep = ok[c] & (w > 0)
    y, c, b, m, f, w = y[keep], c[keep], b[keep], m[keep], f[keep], w[keep]
    if init is None:
        theta = np.zeros(P)
        a = np.full(K, -np.inf)
        a[ok] = np.log(sy[ok] / sw[ok])
        alpha = 1.0
    else:
        theta, a, alpha = init["theta"].copy(), init["a"].copy(), init["alpha"]
        a[~ok] = -np.inf
        bad = ok & ~np.isfinite(a)
        a[bad] = np.log(sy[bad] / sw[bad])
    gb = b.astype(np.int64) * NM + m
    for it in range(max_iter):
        eta = a[c] + _eta_theta(theta, b, m, f)
        mu = np.exp(eta)
        den = 1.0 + alpha * mu
        r = w * (y - mu) / den
        h = w * mu / den
        # gradients
        ga = np.bincount(c, weights=r, minlength=K)
        rb = np.bincount(b, weights=r, minlength=NB_BINS)
        rm = np.bincount(m, weights=r, minlength=NM)
        g = np.r_[rb[1:], rm[1:], np.sum(r * f)]
        # information
        D = np.bincount(c, weights=h, minlength=K)
        S0 = np.bincount(gb, weights=h, minlength=NB_BINS * NM).reshape(NB_BINS, NM)
        hf = h * f
        S1b = np.bincount(b, weights=hf, minlength=NB_BINS)
        S1m = np.bincount(m, weights=hf, minlength=NM)
        S2 = float(np.sum(hf * f))
        C = np.zeros((P, P))
        nb1 = NB_BINS - 1
        C[:nb1, :nb1] = np.diag(S0.sum(axis=1)[1:])
        C[nb1:nb1 + NM - 1, nb1:nb1 + NM - 1] = np.diag(S0.sum(axis=0)[1:])
        C[:nb1, nb1:nb1 + NM - 1] = S0[1:, 1:]
        C[nb1:nb1 + NM - 1, :nb1] = S0[1:, 1:].T
        C[:nb1, -1] = C[-1, :nb1] = S1b[1:]
        C[nb1:nb1 + NM - 1, -1] = C[-1, nb1:nb1 + NM - 1] = S1m[1:]
        C[-1, -1] = S2
        Bcb = np.bincount(c * NB_BINS + b, weights=h, minlength=K * NB_BINS).reshape(K, NB_BINS)[:, 1:]
        Bcm = np.bincount(c * NM + m, weights=h, minlength=K * NM).reshape(K, NM)[:, 1:]
        Bcf = np.bincount(c, weights=hf, minlength=K)
        B = np.hstack([Bcb, Bcm, Bcf[:, None]])
        Dinv = np.where(D > 0, 1.0 / np.maximum(D, 1e-300), 0.0)
        Sch = C - (B * Dinv[:, None]).T @ B
        rhs = g - B.T @ (Dinv * ga)
        dtheta = np.linalg.solve(Sch + 1e-12 * np.eye(P), rhs)
        da = Dinv * (ga - B @ dtheta)
        da[~ok] = 0.0
        # step halving on the likelihood
        ll0 = loglik(y, mu, w, alpha)
        step = 1.0
        for _ in range(30):
            th1, a1 = theta + step * dtheta, a + step * da
            mu1 = np.exp(a1[c] + _eta_theta(th1, b, m, f))
            if np.all(np.isfinite(mu1)) and loglik(y, mu1, w, alpha) >= ll0 - 1e-9 * abs(ll0):
                break
            step /= 2.0
        theta, a = th1, a1
        small = np.max(np.abs(step * dtheta)) < tol and np.max(np.abs(step * da[ok])) < tol
        if alpha_mode == "every":
            alpha_new = _alpha_mle(y, mu1, w, alpha)
            conv = small and abs(np.log(alpha_new / alpha)) < 1e-6
            alpha = alpha_new
        elif small and phase == 0:
            alpha, phase, conv = _alpha_mle(y, mu1, w, alpha), 1, False
        else:
            conv = small
        if conv:
            break
    mu = np.exp(a[c] + _eta_theta(theta, b, m, f))
    return {"theta": theta, "a": a, "alpha": alpha, "ok": ok, "iterations": it + 1,
            "loglik": loglik(y, mu, w, alpha), "n": int(keep.sum())}


def predict(model, c, b, m, f):
    return np.exp(model["a"][c] + _eta_theta(model["theta"], b, m, f))


def named(theta) -> dict:
    out = {f"dc_bin_{k}": float(theta[k - 1]) for k in range(1, NB_BINS)}
    out.update({f"month_{k + 1}": float(theta[NB_BINS - 1 + k - 1]) for k in range(1, NM)})
    out["ffmc"] = float(theta[-1])
    return out

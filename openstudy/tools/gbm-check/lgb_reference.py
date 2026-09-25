"""LightGBM itself on the lesson's data, the same folds and the same settings as check.mjs,
and again with only its binning changed, to show how much its own score moves with that."""
import json, numpy as np, lightgbm as lgb
D = json.load(open("regencies.json")); fo = json.load(open("folds.json"))
X = np.array([[np.nan if v is None else v for v in r[6]] for r in D["rows"]]); y = np.array([r[5] for r in D["rows"]])
base = dict(objective="regression", learning_rate=0.03, num_leaves=15, min_data_in_leaf=10, verbose=-1,
            bagging_fraction=1.0, feature_fraction=1.0, lambda_l1=0.0, lambda_l2=0.0, seed=7, deterministic=True, force_row_wise=True)
r2 = lambda a, b: float(1 - ((a - b) ** 2).sum() / ((a - a.mean()) ** 2).sum())
def cv(name, max_bin, shared):
    P = dict(base, max_bin=max_bin); f = np.array(fo[name]); oof = np.zeros(len(y))
    full = lgb.Dataset(X, y, params=P, free_raw_data=False).construct() if shared else None
    for k in np.unique(f):
        te = f == k
        ds = lgb.Dataset(X[~te], y[~te], params=P, reference=full) if shared else lgb.Dataset(X[~te], y[~te], params=P)
        oof[te] = lgb.train(P, ds, 600).predict(X[te])
    return round(r2(y, oof), 4)
fit = lgb.train(dict(base, max_bin=63), lgb.Dataset(X, y), 600)
variants = [{"max_bin": mb, "bins": "per fold" if not sh else "from all regencies",
             "lopo_r2": cv("lopo", mb, sh), "random_r2": cv("rand", mb, sh)} for mb in (63, 255) for sh in (False, True)]
print(json.dumps({"version": lgb.__version__, "fit_r2": round(r2(y, fit.predict(X)), 4), "variants": variants}))

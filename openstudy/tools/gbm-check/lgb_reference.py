"""LightGBM itself on the same made-up points and settings as check.mjs (its defaults:
learning rate 0.1, 31 leaves, 20 per leaf, 255 bins, 100 trees), and again with 63 bins,
to show how much its own score moves with binning alone."""
import json, numpy as np, lightgbm as lgb
D = json.load(open("data.json"))
base = dict(learning_rate=0.1, num_leaves=31, min_data_in_leaf=20, verbose=-1, bagging_fraction=1.0,
            feature_fraction=1.0, lambda_l1=0.0, lambda_l2=0.0, seed=7, deterministic=True, force_row_wise=True)
def run(d, objective, max_bin):
    X = np.array(d["X"]).reshape(len(d["y"]), -1); y = np.array(d["y"]); tr, te = np.array(d["train"]), np.array(d["test"])
    P = dict(base, objective=objective, max_bin=max_bin)
    m = lgb.train(P, lgb.Dataset(X[tr], y[tr], params=P), 100); p = m.predict(X[te])
    if objective == "binary":
        pc = np.clip(p, 1e-15, 1 - 1e-15)
        return {"test_acc": round(float(((p > 0.5) == (y[te] > 0.5)).mean()), 4),
                "test_logloss": round(float(-(y[te] * np.log(pc) + (1 - y[te]) * np.log(1 - pc)).mean()), 4)}
    return {"test_rmse": round(float(np.sqrt(((p - y[te]) ** 2).mean())), 4)}
out = {"version": lgb.__version__, "shapes": {}, "shapes_63": {}}
for k, d in D["shapes"].items():
    out["shapes"][k] = run(d, "binary", 255); out["shapes_63"][k] = run(d, "binary", 63)
out["line"] = run(D["line"], "regression", 255)
print(json.dumps(out))

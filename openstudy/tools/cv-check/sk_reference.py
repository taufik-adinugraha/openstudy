"""scikit-learn on exactly the splits and guesses check.mjs wrote: KFold and TimeSeriesSplit
fold for fold, KNeighborsRegressor guess for guess."""
import json, numpy as np, sklearn
from sklearn.model_selection import KFold, TimeSeriesSplit
from sklearn.neighbors import KNeighborsRegressor
D = json.load(open("data.json"))
same = lambda ours, theirs: len(ours) == len(theirs) and all(o["train"] == list(map(int, a)) and o["test"] == list(map(int, b)) for o, (a, b) in zip(ours, theirs))
kf = [same(c["folds"], list(KFold(c["k"]).split(np.arange(c["n"])))) for c in D["kfold"]]
ts, ts_err = [], 0
for c in D["tss"]:
    try:
        theirs = list(TimeSeriesSplit(n_splits=c["k"], gap=c["gap"], max_train_size=c["maxTrain"] or None, test_size=c["testSize"] or None).split(np.arange(c["n"])))
    except ValueError:
        theirs = "error"
    if theirs == "error" or c["folds"] == "error":
        ts.append(theirs == c["folds"]); ts_err += theirs == "error"
    else:
        ts.append(same(c["folds"], theirs))
K = D["knn"]; X = np.array(K["X"]).reshape(-1, 1); q = np.array(K["q"]).reshape(-1, 1); worst, count = 0.0, 0
for k, ours in K["preds"].items():
    theirs = KNeighborsRegressor(n_neighbors=int(k), algorithm="brute").fit(X, np.array(K["y"])).predict(q)
    worst = max(worst, float(np.abs(np.array(ours) - theirs).max())); count += len(ours)
print(json.dumps({"version": sklearn.__version__,
                  "kfold": {"configs": len(kf), "identical": sum(kf)},
                  "time_series_split": {"configs": len(ts), "identical": sum(ts), "refused_by_both": ts_err},
                  "neighbours": {"guesses": count, "max_abs_difference": worst}}))

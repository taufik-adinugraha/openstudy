"""VM step 5, the second measure (spec "The second measure: a headline model"; SM-1, SM-2, SM-6; "Operations" 5).

    python3 -I pipeline/revamp_model.py a      after the outlet audit and the title sample (laptop step 2)
    python3 -I pipeline/revamp_model.py b      after SM-1 and SM-2 on the laptop (data/checks/SM-2.json)

(a) Each of the three candidates is downloaded here (never on the laptop), its revision recorded, and it scores
    SM-1's 600 headlines; then it times 1,000 titles of the title sample on one thread (SM-6): every 85th title, so
    the timing spans all strata and months. The scores go to data/revamp/unread/ and are not read until the coders'
    labels exist. Stop (exit 3): every candidate projects over 8 hours for the 85,000 titles.
(b) The model SM-2 chose scores the whole title sample on one thread, in chunks of 1,000 (resumable). If its
    projection is over 8 hours, the next model in SM-2's order that is within 8 hours is used; if none is, the second
    measure is not run (exit 3).

Input: the title stripped of a last segment after " - " or " | " of 40 characters or fewer (the laptop writes it as
`headline`), cut at 64 tokens (the title's own tokens; the model's special tokens are added after). Output: the label
with the highest probability, and P(positive) - P(negative). The zero-shot candidate pairs each headline with "The tone
of this headline is {}." for "positive", "neutral" and "negative" and normalises the three entailment scores, as the
zero-shot pipeline does with one label per text.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

CANDIDATES = {
    "clapAI/modernBERT-base-multilingual-sentiment": {"kind": "classifier", "licence": "Apache 2.0"},
    "lxyuan/distilbert-base-multilingual-cased-sentiments-student": {"kind": "classifier", "licence": "Apache 2.0"},
    "MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7": {"kind": "zeroshot", "licence": "MIT"},
}
ZS_LABELS = ("positive", "neutral", "negative")
ZS_TEMPLATE = "The tone of this headline is {}."
MAX_TOKENS = 64
N_TITLES = 85_000
MAX_HOURS = 8.0
TITLES = rc.OUT / "titles"
MODEL_DIR = rc.OUT / "model"


def short(name: str) -> str:
    return name.split("/")[1]


class Scorer:
    def __init__(self, name: str, revision: str | None = None):
        """Downloads the model here (the VM), one set of weights only (safetensors when the repository has them),
        at a pinned revision: the latest commit in part (a), part (a)'s commit in part (b)."""
        import torch
        from huggingface_hub import HfApi, snapshot_download
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        torch.set_num_threads(1)
        self.name, self.kind = name, CANDIDATES[name]["kind"]
        info = HfApi().model_info(name, revision=revision)
        files = [s.rfilename for s in info.siblings or []]
        weights = "*.safetensors" if any(f.endswith(".safetensors") for f in files) else "*.bin"
        path = snapshot_download(name, revision=info.sha, cache_dir=str(MODEL_DIR / "hf"),
                                 allow_patterns=["*.json", "*.txt", "*.model", "tokenizer*", "spm*",
                                                 "sentencepiece*", weights])
        self.revision = info.sha
        self.tok = AutoTokenizer.from_pretrained(path)
        self.model = AutoModelForSequenceClassification.from_pretrained(path).eval()
        lab = {i: str(v).lower() for i, v in self.model.config.id2label.items()}
        if self.kind == "classifier":
            self.pos = [i for i, v in lab.items() if v.startswith("pos")]
            self.neg = [i for i, v in lab.items() if v.startswith("neg")]
            self.neu = [i for i, v in lab.items() if v.startswith("neu")]
            if not (len(self.pos) == len(self.neg) == len(self.neu) == 1):
                raise SystemExit(f"{name}: labels are not positive/neutral/negative: {lab}")
        else:
            self.ent = [i for i, v in lab.items() if v.startswith("entail")]
            if len(self.ent) != 1:
                raise SystemExit(f"{name}: no entailment label: {lab}")
            self.hyp = [self.tok(ZS_TEMPLATE.format(x), add_special_tokens=False)["input_ids"] for x in ZS_LABELS]

    def _ids(self, text: str) -> list[int]:
        return self.tok(text, add_special_tokens=False)["input_ids"][:MAX_TOKENS]

    def score(self, texts: list[str], batch: int = 32) -> list[tuple[str, float, float, float]]:
        """(label, P(positive), P(neutral), P(negative)) per text."""
        import torch
        out = []
        for i in range(0, len(texts), batch):
            chunk = texts[i:i + batch]
            with torch.no_grad():
                if self.kind == "classifier":
                    enc = [self.tok.prepare_for_model(self._ids(t), add_special_tokens=True) for t in chunk]
                    b = self.tok.pad(enc, return_tensors="pt")
                    p = torch.softmax(self.model(**b).logits, dim=-1)
                    probs = [(float(r[self.pos[0]]), float(r[self.neu[0]]), float(r[self.neg[0]])) for r in p]
                else:
                    enc = [self.tok.prepare_for_model(self._ids(t), h, add_special_tokens=True)
                           for t in chunk for h in self.hyp]
                    b = self.tok.pad(enc, return_tensors="pt")
                    ent = self.model(**b).logits[:, self.ent[0]].reshape(len(chunk), 3)
                    p = torch.softmax(ent, dim=-1)
                    probs = [(float(r[0]), float(r[1]), float(r[2])) for r in p]
            for pp, pu, pn in probs:
                lab = ("positive", "neutral", "negative")[max(range(3), key=lambda j: (pp, pu, pn)[j])]
                out.append((lab, pp, pu, pn))
        return out


def versions() -> dict:
    import torch
    import transformers
    return {"torch": torch.__version__, "transformers": transformers.__version__, "threads": 1}


def write_scores(path: Path, ids: list[str], scores: list) -> None:
    import pandas as pd
    df = pd.DataFrame({"id": ids, "label": [s[0] for s in scores], "p_pos": [s[1] for s in scores],
                       "p_neu": [s[2] for s in scores], "p_neg": [s[3] for s in scores]})
    df["score"] = df["p_pos"] - df["p_neg"]
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)


def part_a() -> int:
    import pandas as pd
    sm1 = pd.read_parquet(TITLES / "sm1_items.parquet")
    titles = pd.read_parquet(TITLES / "title_sample.parquet")
    timing_set = titles.iloc[::85].head(1000)
    rec = rc.read_json(MODEL_DIR / "part_a.json", {"candidates": {}})
    for name in CANDIDATES:
        if name in rec["candidates"]:
            continue
        t0 = time.time()
        sc = Scorer(name)
        load_s = time.time() - t0
        write_scores(rc.UNREAD / f"model_sm1_{short(name)}.parquet", sm1["id"].tolist(),
                     sc.score(sm1["headline"].tolist()))
        t1 = time.time()
        sc.score(timing_set["headline"].tolist())
        secs = time.time() - t1
        hours = secs / len(timing_set) * N_TITLES / 3600
        rec["candidates"][name] = {"revision": sc.revision, "licence": CANDIDATES[name]["licence"],
                                   "load_seconds": load_s, "timing_titles": len(timing_set),
                                   "timing_seconds": secs, "projected_hours_85000": hours,
                                   "within_8_hours": hours <= MAX_HOURS, "sm1_scored": len(sm1)}
        rec.update(versions=versions(), code_md5=rc.code_hashes())
        rc.write_json(MODEL_DIR / "part_a.json", rec)
        rc.log(f"  {name}: revision {sc.revision[:12]}, {hours:.1f} h projected for 85,000 titles")
    if not any(c["within_8_hours"] for c in rec["candidates"].values()):
        rec["outcome"] = "stop: every candidate projects over 8 hours (SM-6); the second measure is not run"
        rc.write_json(MODEL_DIR / "part_a.json", rec)
        rc.log("STOP: " + rec["outcome"])
        return rc.STOP
    rec["outcome"] = "SM-1's headlines scored (unread) and every candidate timed"
    rc.write_json(MODEL_DIR / "part_a.json", rec)
    return rc.OK


def part_b() -> int:
    import pandas as pd
    a = rc.read_json(MODEL_DIR / "part_a.json")
    sm2 = rc.read_json(rc.CHECKS / "SM-2.json")
    if not a or not sm2:
        raise SystemExit("part (a) and SM-2 (data/checks/SM-2.json from the laptop) come first")
    order = sm2.get("order") or ([sm2["chosen"]] if sm2.get("chosen") else [])
    pick = next((m for m in order if a["candidates"].get(m, {}).get("within_8_hours")), None)
    rec = {"sm2_order": order, "chosen_by_sm2": sm2.get("chosen"), "used": pick}
    if pick is None:
        rec["outcome"] = "not run: no model in SM-2's order is within 8 hours (SM-6), or SM-2 chose none"
        rc.write_json(MODEL_DIR / "part_b.json", rec)
        rc.log("STOP: " + rec["outcome"])
        return rc.STOP
    titles = pd.read_parquet(TITLES / "title_sample.parquet")
    sc = Scorer(pick, revision=a["candidates"][pick]["revision"])
    if sc.revision != a["candidates"][pick]["revision"]:
        raise SystemExit(f"{pick}: the revision differs from part (a)'s ({sc.revision} against "
                         f"{a['candidates'][pick]['revision']})")
    out_dir = rc.UNREAD / "model_titles"
    t0 = time.time()
    for i in range(0, len(titles), 1000):
        p = out_dir / f"chunk_{i // 1000:03d}.parquet"
        if p.exists():
            continue
        part = titles.iloc[i:i + 1000]
        write_scores(p, part["id"].tolist(), sc.score(part["headline"].tolist()))
        if (i // 1000) % 10 == 9:
            rc.log(f"  {i + len(part):,} of {len(titles):,} titles scored, {(time.time() - t0) / 3600:.2f} h")
    rec.update(outcome="scored", titles=len(titles), hours=(time.time() - t0) / 3600, revision=sc.revision,
               versions=versions(), code_md5=rc.code_hashes(), finished_utc=rc.utc_now())
    rc.write_json(MODEL_DIR / "part_b.json", rec)
    return rc.OK


def main() -> int:
    rc.setup_log("model")
    part = (sys.argv[1:] or [""])[0]
    if part not in ("a", "b"):
        raise SystemExit("usage: revamp_model.py a|b")
    rc.log(f"step 5 ({part}), the headline model")
    with rc.heavy_lock():
        return part_a() if part == "a" else part_b()


if __name__ == "__main__":
    rc.main_guard(main)

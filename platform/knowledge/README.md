# Provenance — knowledge assistant

Answers questions from an organisation's own documents, spreadsheets and databases,
with a citation for every claim and an explicit refusal when the documents do not hold
the answer.

Served at `/knowledge/`, API proxied at `/knowledge/api` on the same origin.

## Choosing the embedder

`EMBED_PROVIDER` selects one. Hosted by default; local when documents cannot leave the
machine, which for government and enterprise work is a requirement rather than a
preference.

```sh
EMBED_PROVIDER=gemini   EMBED_MODEL_HOSTED=gemini-embedding-001   # default
EMBED_PROVIDER=local    EMBED_MODEL=BAAI/bge-m3
```

Switching either one changes the vector width, so the whole corpus is re-embedded on
the next start. The embedder that wrote the stored vectors is recorded in `meta`, and a
partial re-embed leaves that record alone so the next start resumes rather than
declaring success.

### Why not multilingual-e5

Measured on this corpus as the gap between the worst answerable question's best score
and the best unanswerable question's. Positive means a threshold exists at all:

| model | dim | RSS | Indonesian | English |
|---|---|---|---|---|
| multilingual-e5-small | 384 | +748 MB | +0.012 | **−0.022** |
| multilingual-e5-base | 768 | +1,116 MB | **−0.029** | **−0.024** |
| multilingual-e5-large | 1024 | +1,205 MB | **−0.004** | **−0.003** |
| BAAI/bge-m3 | 1024 | +576 MB | +0.022 | +0.055 |
| gemini-embedding-001 | 3072 | ~0 | +0.023 | +0.045 |

Every e5 size inverts: an unanswerable question outscores an answerable one, so no
threshold can separate them and the larger models are no better than the small one.
The cause is range, not capacity — e5 compresses everything into 0.74–0.89, where a
hair of separation is all there is, while bge-m3 and the hosted model spread the same
questions across 0.37–0.72. bge-m3 is also *smaller* in memory than e5-small.

Two things worth knowing before trusting a benchmark like this one:

**Separation is not precision.** An early version measured only how far apart the
scores were, and reported a spectacular result for `gemini-embedding-2` — against a
corpus matrix of 28 rows instead of 1,383, because that model does not batch: a request
with fifty inputs returns one embedding, and the caller zipped the short result against
its inputs and silently dropped the rest. The number looked great because there was
almost nothing to retrieve from. Both a length check and a precision check (does a
passage containing the answer come back in the top five) exist now.

**`gemini-embedding-2` does not batch. `001` does.** Same 3072 dimensions, and faster
per call.

## Refusing to answer

Two gates, in order, and only the second is a judgement.

**The floor** is a pre-filter whose only job is to avoid paying for a question with
nothing plausible behind it. It is set *below* the worst answerable question rather
than between the groups, because a pre-filter that refuses a real question wastes what
a model call would have recovered. It is per language — Indonesian 0.65, English 0.60 —
because English scores run about 0.07 lower throughout, and one number cannot serve
both: the worst answerable English question scores below the best unanswerable
Indonesian one.

**The model's reading** is the decision. It returns `relevant: true|false` and refuses
when the passages concern an adjacent matter, a different policy or a different period.
This is the gate that catches what a threshold cannot:

> *"What is the penalty for breaching the procurement policy?"* scores **0.723** — higher
> than several genuinely answerable questions — against a corpus that contains **no
> procurement document at all**. The passages really are about sanctions, just the wrong
> ones. Only reading them reveals that.

Query translation used to sit here too, and was necessary while e5 was in use: an
English question against Indonesian documents scored so badly that the groups inverted.
The current embedders keep the ordering across languages, so the translation call is
gone.

## Cost

`PROVENANCE_SESSION_CAP_USD` (default 0.10) caps per-question spend over a rolling
`PROVENANCE_BUDGET_WINDOW_HOURS` (24). `PROVENANCE_FREE_TIER=1` switches the meter to
counting requests instead of dollars, and labels the dollar figure as what the same
usage would cost if billed — a free-tier key is limited by requests per minute, not by
money, and a meter showing a bill nobody is sending is a meter nobody should trust.

Indexing is excluded from that cap. Embedding this corpus costs about eight cents,
which would consume most of a ten-cent ceiling and then block every answer; it is a
setup cost, reported separately as `indexing_usd`.

Uploads are limited three ways, because each catches a different way of spending too
much: **8 MB** per file, **1,200 passages** per file (checked after extraction, before
paying to embed), and **40 MB / 25 files** per 24 hours — the last is the one a per-file
cap misses when a hundred small files arrive in a row.

## The honest limit

A confident refusal depends on the model reading the passages correctly, and a
sufficiently plausible question about a topic the library half-covers can still get
through. The floor cannot help there, and neither can a better embedder. Say so in a
demo rather than letting someone discover it.

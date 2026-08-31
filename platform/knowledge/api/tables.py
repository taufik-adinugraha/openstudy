"""Tabular sources, answered by query rather than by retrieval.

A spreadsheet does not belong in a vector index. "What did we spend by region last
year" is arithmetic over every row; retrieving the eight rows most similar to the
question and summing those would produce a confident wrong number, which is the one
failure this product exists to avoid. So tables land in DuckDB and are answered with
SQL, and the citation is the query itself plus the rows it returned — a reader can
re-run it, which is a stronger claim than any passage citation.

Every query is read-only twice over: the connection is opened read_only, and the
statement is checked before it is sent.
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path

import duckdb

DB_PATH = Path(__file__).resolve().parent / "tables.duckdb"
CATALOGUE = "_pustaka_tables"
GLOSSARY = "_pustaka_columns"
MAX_ROWS = 200                     # a demo answer, not a data export
SAMPLE_VALUES = 3

_WRITE = re.compile(
    r"\b(insert|update|delete|drop|create|alter|attach|detach|copy|install|load|"
    r"pragma|export|import|vacuum|checkpoint|call|reset)\b", re.I)


class SqlRefused(Exception):
    """The statement was not a plain read, so it was never executed."""


def _ident(name: str) -> str:
    """A filename becomes a SQL identifier, or the query language leaks upward."""
    s = re.sub(r"[^0-9a-zA-Z]+", "_", Path(name).stem.lower()).strip("_")
    if not s or s[0].isdigit():
        s = f"t_{s}"
    return s[:48]


def _write_con() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(str(DB_PATH))
    con.execute(f"""CREATE TABLE IF NOT EXISTS {CATALOGUE} (
        table_name TEXT PRIMARY KEY, title TEXT, source TEXT,
        n_rows BIGINT, n_cols INTEGER, added_at TEXT, issues TEXT)""")
    try:                                   # a store written before diagnostics existed
        con.execute(f"ALTER TABLE {CATALOGUE} ADD COLUMN issues TEXT")
    except duckdb.Error:
        pass
    con.execute(f"""CREATE TABLE IF NOT EXISTS {GLOSSARY} (
        table_name TEXT, column_name TEXT, described_as TEXT,
        PRIMARY KEY (table_name, column_name))""")
    return con


def _read_con() -> duckdb.DuckDBPyConnection:
    if not DB_PATH.exists():
        _write_con().close()
    return duckdb.connect(str(DB_PATH), read_only=True)


def _rows_from_xlsx(path: Path) -> tuple[list[str], list[list]]:
    from openpyxl import load_workbook

    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    wb.close()
    if not any(any(c is not None and str(c).strip() != "" for c in r) for r in rows):
        raise ValueError("the first sheet is empty")
    h = _header_row(rows)
    header = [str(c).strip() if c is not None and str(c).strip() != "" else f"col_{i}"
              for i, c in enumerate(rows[h])]
    return header, rows[h + 1:]


def _header_row(rows: list[list], look: int = 12) -> int:
    """Which row is the header.

    Exported spreadsheets routinely carry a title banner and a blank line above the
    real header, and a banner is not an empty row — it is one filled cell. So pick the
    row with the most filled cells, preferring one whose cells are all text, since a
    header is labels and the rows beneath it usually are not.
    """
    best_i, best = 0, -1.0
    for i, r in enumerate(rows[:look]):
        filled = [c for c in r if c is not None and str(c).strip() != ""]
        if not filled:
            continue
        all_text = all(isinstance(c, str) for c in filled)
        score = len(filled) + (0.5 if all_text else 0.0)
        if score > best:
            best, best_i = score, i
    return best_i


def ingest_table(path: Path, title: str) -> dict:
    """Load one CSV or spreadsheet into DuckDB and register it."""
    name = _ident(path.name)
    con = _write_con()
    try:
        con.execute(f'DROP TABLE IF EXISTS "{name}"')
        synthetic = False
        if path.suffix.lower() == ".csv":
            # Ask whether there is a header rather than asserting one: forcing
            # header=true on a headerless file turns its first record into the column
            # names and silently loses that row.
            has_header = sniff_csv_header(path)
            if has_header is False:
                synthetic = True
                con.execute(f'CREATE TABLE "{name}" AS '
                            f'SELECT * FROM read_csv_auto(?, header=false)', [str(path)])
                for i, (c, _) in enumerate(
                        [(d[0], d[1]) for d in con.execute(f'DESCRIBE "{name}"').fetchall()], 1):
                    con.execute(f'ALTER TABLE "{name}" RENAME "{c}" TO "c{i}"')
            else:
                con.execute(f'CREATE TABLE "{name}" AS '
                            f'SELECT * FROM read_csv_auto(?, header=true)', [str(path)])
        elif path.suffix.lower() in (".xlsx", ".xlsm"):
            header, body = _rows_from_xlsx(path)
            cols = []
            seen: dict[str, int] = {}
            for h in header:
                c = _ident(h) or "col"
                seen[c] = seen.get(c, 0) + 1
                cols.append(c if seen[c] == 1 else f"{c}_{seen[c]}")
            # if the detected header row is itself data, the sheet has no labels
            if all(DATA_LOOKING.match(str(h)) for h in header if str(h).strip()):
                synthetic = True
                cols = [f"c{i}" for i in range(1, len(header) + 1)]
                body = [list(header)] + body        # that row was data, keep it
            decl = ", ".join('"' + c + '" VARCHAR' for c in cols)
            con.execute(f'CREATE TABLE "{name}" ({decl})')
            if body:
                ph = ", ".join("?" for _ in cols)
                padded = [[None if v is None else str(v)
                           for v in (list(r) + [None] * len(cols))[:len(cols)]] for r in body]
                con.executemany(f'INSERT INTO "{name}" VALUES ({ph})', padded)
            # everything arrived as text, so promote what is really numeric or a date
            _retype(con, name, cols)
        else:
            raise ValueError(f"unsupported table type: {path.suffix}")

        n_rows = con.execute(f'SELECT count(*) FROM "{name}"').fetchone()[0]
        desc = con.execute(f'DESCRIBE "{name}"').fetchall()
        issues = coerce_mixed(con, name) + diagnose(con, name, synthetic)
        desc = con.execute(f'DESCRIBE "{name}"').fetchall()      # _num siblings may exist now
        con.execute(f"DELETE FROM {CATALOGUE} WHERE table_name = ?", [name])
        con.execute(f"INSERT INTO {CATALOGUE} VALUES (?, ?, ?, ?, ?, ?, ?)",
                    [name, title, path.name, n_rows, len(desc),
                     datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"),
                     json.dumps(issues)])
    finally:
        con.close()
    return {"table": name, "rows": n_rows, "columns": [d[0] for d in desc],
            "issues": issues}


def _retype(con: duckdb.DuckDBPyConnection, name: str, cols: list[str]) -> None:
    """Promote all-numeric and all-date text columns so aggregates work."""
    for c in cols:
        for sql_type in ("BIGINT", "DOUBLE", "DATE"):
            bad = con.execute(
                f'SELECT count(*) FROM "{name}" '
                f'WHERE "{c}" IS NOT NULL AND TRY_CAST("{c}" AS {sql_type}) IS NULL').fetchone()[0]
            if bad == 0:
                con.execute(f'ALTER TABLE "{name}" ALTER "{c}" TYPE {sql_type}')
                break


def list_tables() -> list[dict]:
    if not DB_PATH.exists():
        return []
    con = _read_con()
    try:
        rows = con.execute(
            f"SELECT table_name, title, source, n_rows, n_cols, added_at, issues "
            f"FROM {CATALOGUE} ORDER BY added_at").fetchall()
        out = []
        for t, title, src, n, ncol, at, iss in rows:
            cols = con.execute(f'DESCRIBE "{t}"').fetchall()
            out.append({"table": t, "title": title, "source": src, "rows": n,
                        "added_at": at, "issues": json.loads(iss) if iss else [],
                        "columns": [{"name": c[0], "type": c[1]} for c in cols]})
        return out
    finally:
        con.close()


def schema_text() -> str:
    """The compact description a model needs to write correct SQL, with a few real
    values per column so it does not invent category spellings."""
    gloss = glossary()
    con = _read_con()
    try:
        parts = []
        for t in list_tables():
            lines = [f'TABLE "{t["table"]}"  ({t["rows"]} rows)  -- {t["title"]}']
            for iss in t.get("issues", []):
                # the model must see these or it will happily sum a totals row
                lines.append(f'  !! {iss["level"].upper()}: {iss["message"]}')
            for c in t["columns"]:
                bit = f'  "{c["name"]}" {c["type"]}'
                said = gloss.get(t["table"], {}).get(c["name"])
                if said:
                    bit += f"  -- {said}"
                if c["type"].upper() in ("VARCHAR", "TEXT"):
                    try:
                        vals = con.execute(
                            f'SELECT DISTINCT "{c["name"]}" FROM "{t["table"]}" '
                            f'WHERE "{c["name"]}" IS NOT NULL LIMIT {SAMPLE_VALUES}').fetchall()
                        if vals:
                            bit += "  e.g. " + ", ".join(repr(str(v[0])[:24]) for v in vals)
                    except duckdb.Error:
                        pass
                lines.append(bit)
            parts.append("\n".join(lines))
        return "\n\n".join(parts)
    finally:
        con.close()


def check_sql(sql: str) -> str:
    """Return the statement if it is a single plain read, else refuse it."""
    s = (sql or "").strip().rstrip(";").strip()
    if not s:
        raise SqlRefused("empty statement")
    if ";" in s:
        raise SqlRefused("only one statement at a time")
    if not re.match(r"^\s*(select|with)\b", s, re.I):
        raise SqlRefused("only SELECT and WITH are allowed")
    hit = _WRITE.search(s)
    if hit:
        raise SqlRefused(f"'{hit.group(0)}' is not allowed — this connection only reads")
    return s


def run_sql(sql: str, limit: int = MAX_ROWS) -> dict:
    s = check_sql(sql)
    con = _read_con()
    try:
        cur = con.execute(f"SELECT * FROM ({s}) LIMIT {int(limit) + 1}")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
    except duckdb.Error as e:
        raise SqlRefused(str(e).split("\n")[0]) from e
    finally:
        con.close()
    truncated = len(rows) > limit
    return {"sql": s, "columns": cols,
            "rows": [[None if v is None else (float(v) if isinstance(v, complex) else v)
                      for v in r] for r in rows[:limit]],
            "n_rows": min(len(rows), limit), "truncated": truncated}


def examples(table: dict) -> list[dict]:
    """Questions this table can answer, with the SQL already written.

    These exist so the feature is demonstrable without a model key: they are real
    queries executed against the real table, not canned output.
    """
    t = table["table"]
    nums = [c["name"] for c in table["columns"]
            if c["type"].upper().split("(")[0] in
            ("BIGINT", "DOUBLE", "INTEGER", "DECIMAL", "HUGEINT", "FLOAT")]
    cats = [c["name"] for c in table["columns"] if c["type"].upper() in ("VARCHAR", "TEXT")]
    out = [{"q": "How many rows are there?", "sql": f'SELECT count(*) AS rows FROM "{t}"'}]
    if cats:
        out.append({"q": f"How many distinct values of {cats[0]}?",
                    "sql": f'SELECT count(DISTINCT "{cats[0]}") AS distinct_values FROM "{t}"'})
    if nums and cats:
        out.append({"q": f"Total {nums[0]} by {cats[0]}, largest first",
                    "sql": f'SELECT "{cats[0]}", sum("{nums[0]}") AS total_{_ident(nums[0])}\n'
                           f'FROM "{t}" GROUP BY 1 ORDER BY 2 DESC LIMIT 20'})
    if nums:
        out.append({"q": f"Range and average of {nums[0]}",
                    "sql": f'SELECT min("{nums[0]}") AS lowest, avg("{nums[0]}") AS average, '
                           f'max("{nums[0]}") AS highest FROM "{t}"'})
    return out

# ── validation ──────────────────────────────────────────────────────────────────
#
# A spreadsheet can be wrong in ways that do not raise. Two matter most, and both
# were live defects before this existed:
#
#   no header row  — the first record becomes the column names, so the schema is
#                    data, one row is silently eaten, and any SQL written against
#                    those names is meaningless.
#   footer totals  — a trailing "TOTAL" row is summed along with the rows it totals,
#                    so every aggregate silently doubles. Nothing errors.
#
# The first is loud once you look; the second is invisible, which makes it the
# dangerous one. So the loader reports what it found, refuses nothing it can load,
# and carries the warnings into the schema the model sees and the answer the reader
# sees.

OPAQUE_NAME = re.compile(
    r"^(?:[a-z]|col|column|field|var|kolom|unnamed(?:[:_ ]*\d+)?|x|f)[\s_\-]*\d*$", re.I)


def opaque_columns(cols: list[str]) -> list[str]:
    """Column names that carry no meaning: 'A', 'col_3', 'Unnamed: 2', '1'.

    A header that exists is not the same as a header that says anything. SQL written
    against 'B' is guesswork whatever the model does, so these have to be described
    before the table can be asked about.
    """
    return [c for c in cols if OPAQUE_NAME.match(c.strip()) or c.strip().isdigit()]


TOTAL_ROW = re.compile(r"^\s*(grand\s+)?(total|totals|subtotal|sum|jumlah|"
                       r"jumlah\s+total|keseluruhan)\b", re.I)
DATA_LOOKING = re.compile(r"^\s*[-+]?[\d.,]+\s*$|^\s*\d{4}-\d{2}(-\d{2})?\s*$|"
                          r"^\s*(rp|usd|idr)?\s*[\d.,]+\s*$", re.I)


def sniff_csv_header(path: Path) -> bool | None:
    """Does this CSV have a header? None if DuckDB will not say."""
    con = duckdb.connect()
    try:
        row = con.execute("SELECT * FROM sniff_csv(?)", [str(path)]).fetchone()
        cols = [d[0] for d in con.description]
        if "HasHeader" in cols:
            return bool(row[cols.index("HasHeader")])
    except duckdb.Error:
        return None
    finally:
        con.close()
    return None


def diagnose(con: duckdb.DuckDBPyConnection, name: str,
             synthetic_names: bool) -> list[dict]:
    """Everything about this table a reader should be told before trusting a sum."""
    issues: list[dict] = []
    desc = con.execute(f'DESCRIBE "{name}"').fetchall()
    cols = [(d[0], d[1]) for d in desc]
    n_rows = con.execute(f'SELECT count(*) FROM "{name}"').fetchone()[0]

    if n_rows == 0:
        issues.append({"level": "error", "code": "empty",
                       "message": "The file has no data rows."})
        return issues

    if synthetic_names:
        issues.append({"level": "error", "code": "no_header",
                       "message": "No header row was found, so the columns have no names — "
                                  f"they are called c1…c{len(cols)}. Nothing can be asked "
                                  "about this table meaningfully until it has real column "
                                  "names. Add a header row and upload it again."})

    if len(cols) == 1 and n_rows > 1:
        issues.append({"level": "warn", "code": "one_column",
                       "message": "Only one column was found. If this file is not really "
                                  "single-column, its delimiter was not recognised."})

    lower = [c[0].lower() for c in cols]
    dupes = {c for c in lower if lower.count(c) > 1}
    if dupes:
        issues.append({"level": "warn", "code": "duplicate_columns",
                       "message": "Repeated column names: " + ", ".join(sorted(dupes))})

    opaque = opaque_columns([c for c, _ in cols])
    if opaque and not synthetic_names:
        issues.append({"level": "error", "code": "opaque_columns", "columns": opaque,
                       "message": "These columns have names but no meaning, so no query "
                                  "written against them can be trusted: "
                                  + ", ".join(repr(c) for c in opaque)
                                  + ". Say what each one holds and they become askable."})
    elif synthetic_names:
        issues[-1]["columns"] = [c for c, _ in cols]     # the no_header error, made actionable

    data_named = [c for c, _ in cols if DATA_LOOKING.match(c)]
    if data_named and not synthetic_names:
        issues.append({"level": "warn", "code": "header_looks_like_data",
                       "message": "These column names look like values rather than labels, "
                                  "so the first row may be data: "
                                  + ", ".join(repr(c) for c in data_named[:6])})

    # footer totals: a trailing row whose text cell says TOTAL will be summed with
    # the rows it totals
    text_cols = [c for c, t in cols if t.upper() in ("VARCHAR", "TEXT")]
    if text_cols:
        tail = con.execute(
            f'SELECT * FROM "{name}" LIMIT 5 OFFSET GREATEST(0, {n_rows} - 5)').fetchall()
        names = [c for c, _ in cols]
        for r in tail:
            for cname, val in zip(names, r):
                if cname in text_cols and val is not None and TOTAL_ROW.match(str(val)):
                    issues.append({
                        "level": "warn", "code": "footer_total",
                        "message": f"A summary row was found near the end "
                                   f"({cname} = {str(val)!r}). It will be added in by any "
                                   f"SUM or AVG, which would double the answer. Exclude it "
                                   f"with WHERE \"{cname}\" NOT ILIKE 'total%'."})
                    break
            else:
                continue
            break

    # a numeric column that stayed text usually means stray units or thousands marks
    for c, t in cols:
        if t.upper() not in ("VARCHAR", "TEXT"):
            continue
        stats = con.execute(
            f'SELECT count(*) FILTER (WHERE "{c}" IS NOT NULL), '
            f'count(*) FILTER (WHERE TRY_CAST("{c}" AS DOUBLE) IS NOT NULL) FROM "{name}"'
        ).fetchone()
        if stats[0] >= 5 and stats[1] / stats[0] >= 0.8 and stats[1] != stats[0]:
            issues.append({"level": "warn", "code": "mostly_numeric_text",
                           "message": f'Column "{c}" is {stats[1]}/{stats[0]} numeric but '
                                      f"stayed text, so it cannot be summed. Some cells "
                                      f"carry units, symbols or notes."})
    return issues


def describe_columns(table: str, described: dict[str, str]) -> dict:
    """Record what the owner says each column holds."""
    known = {c["name"] for t in list_tables() if t["table"] == table for c in t["columns"]}
    if not known:
        raise SqlRefused(f"no table named {table!r}")
    con = _write_con()
    try:
        for col, text in described.items():
            if col not in known:
                continue
            text = (text or "").strip()[:200]
            con.execute(f"DELETE FROM {GLOSSARY} WHERE table_name = ? AND column_name = ?",
                        [table, col])
            if text:
                con.execute(f"INSERT INTO {GLOSSARY} VALUES (?, ?, ?)", [table, col, text])
        rows = con.execute(
            f"SELECT column_name, described_as FROM {GLOSSARY} WHERE table_name = ?",
            [table]).fetchall()
    finally:
        con.close()
    return {"table": table, "described": dict(rows)}


def glossary(table: str | None = None) -> dict[str, dict[str, str]]:
    if not DB_PATH.exists():
        return {}
    con = _read_con()
    try:
        q = f"SELECT table_name, column_name, described_as FROM {GLOSSARY}"
        rows = con.execute(q + (" WHERE table_name = ?" if table else ""),
                           [table] if table else []).fetchall()
    except duckdb.Error:
        return {}
    finally:
        con.close()
    out: dict[str, dict[str, str]] = {}
    for t, c, d in rows:
        out.setdefault(t, {})[c] = d
    return out


def undescribed(table: dict) -> list[str]:
    """Columns still needing a meaning before this table can be asked about."""
    have = glossary(table["table"]).get(table["table"], {})
    names = [c["name"] for c in table["columns"]]
    return [c for c in opaque_columns(names) if not have.get(c)]


# ── mixed columns ───────────────────────────────────────────────────────────────
#
# A column of "numbers mixed with text" is usually one of three things, and they
# want opposite treatment:
#
#   formatting   "Rp 1.200.000", "1,200", "12 %", "450*"  — the value IS numeric and
#                only the presentation is text. Coercible.
#   non-values   "-", "n/a", "tidak ada", ""              — absence, which must become
#                NULL and never 0, or every average shifts.
#   two meanings  450 alongside "pending approval"        — genuinely not one column of
#                numbers. Must stay text and be said so.
#
# The rule here: attempt a coercion, keep the original column untouched beside it,
# and report exactly how many cells were converted and how many became NULL. A
# silent coercion is worse than no coercion, because a total computed from one is
# indistinguishable from a total computed from clean data.

NULLISH = ("", "-", "--", "n/a", "n.a.", "na", "nil", "null", "none", "#n/a", "#na",
           "?", ".", "tidak ada", "tdk ada", "belum ada", "kosong", "tba", "tbd")


def _numeric_convention(con: duckdb.DuckDBPyConnection, table: str, col: str) -> str:
    """Indonesian sheets write 1.200.000,50 where US sheets write 1,200,000.50.
    Guessing wrong turns a million into 1.2, so decide from the data."""
    rows = con.execute(
        f'SELECT "{col}" FROM "{table}" WHERE "{col}" IS NOT NULL LIMIT 400').fetchall()
    id_style = us_style = 0
    for (v,) in rows:
        t = str(v).strip()
        if re.fullmatch(r"[^\d]*\d{1,3}(\.\d{3})+(,\d+)?[^\d]*", t):
            id_style += 1
        elif re.fullmatch(r"[^\d]*\d{1,3}(,\d{3})+(\.\d+)?[^\d]*", t):
            us_style += 1
    return "id" if id_style > us_style else "us"


def _clean_expr(col: str, convention: str) -> str:
    """SQL that turns a formatted text cell into a number, or NULL."""
    nulls = ", ".join(f"'{v}'" for v in NULLISH)
    stripped = f'trim("{col}")'
    body = (f"replace(replace({stripped}, '.', ''), ',', '.')" if convention == "id"
            else f"replace({stripped}, ',', '')")
    # drop currency words, symbols, spaces, footnote marks and trailing units
    body = f"regexp_replace({body}, '[^0-9.\\-]', '', 'g')"
    return (f"CASE WHEN lower({stripped}) IN ({nulls}) OR {stripped} IS NULL THEN NULL "
            f"ELSE TRY_CAST({body} AS DOUBLE) END")


def coerce_mixed(con: duckdb.DuckDBPyConnection, table: str) -> list[dict]:
    """Add a numeric sibling for each text column that is really numbers in disguise."""
    notes: list[dict] = []
    cols = [(d[0], d[1]) for d in con.execute(f'DESCRIBE "{table}"').fetchall()]
    for col, typ in cols:
        if typ.upper() not in ("VARCHAR", "TEXT") or col.endswith("_num"):
            continue
        conv = _numeric_convention(con, table, col)
        expr = _clean_expr(col, conv)
        nulls = ", ".join(f"'{v}'" for v in NULLISH)
        stat = con.execute(
            f'SELECT count(*), '
            f'  count(*) FILTER (WHERE "{col}" IS NULL OR lower(trim("{col}")) IN ({nulls})), '
            f'  count(*) FILTER (WHERE ({expr}) IS NOT NULL) '
            f'FROM "{table}"').fetchone()
        total, blank, parsed = stat
        real = total - blank
        if real < 3 or parsed == 0:
            continue
        share = parsed / real
        if share < 0.8:
            notes.append({"level": "warn", "code": "mixed_column", "column": col,
                          "message": f'Column "{col}" holds numbers and text together — only '
                                     f"{parsed} of {real} filled cells are numeric. It is left "
                                     f"as text and cannot be summed; the column probably means "
                                     f"two different things and wants splitting."})
            continue
        if parsed == real and typ.upper() in ("VARCHAR", "TEXT"):
            pass                              # entirely numeric once cleaned — still worth a sibling
        con.execute(f'ALTER TABLE "{table}" ADD COLUMN "{col}_num" DOUBLE')
        con.execute(f'UPDATE "{table}" SET "{col}_num" = {expr}')
        notes.append({
            "level": "warn", "code": "coerced_column", "column": col,
            "message": f'Column "{col}" was text but reads as numbers '
                       f'({"Indonesian" if conv == "id" else "English"} number format). '
                       f'A numeric copy "{col}_num" was added for arithmetic and the original '
                       f"kept as it was. {parsed} of {real} filled cells converted"
                       + (f", {real - parsed} could not be read and are empty" if parsed < real else "")
                       + (f", {blank} were blank or marked absent and are empty" if blank else "")
                       + ". Sum the _num column, never the original."})
    return notes

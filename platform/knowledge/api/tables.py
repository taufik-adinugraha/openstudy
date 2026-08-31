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
import re
from pathlib import Path

import duckdb

DB_PATH = Path(__file__).resolve().parent / "tables.duckdb"
CATALOGUE = "_pustaka_tables"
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
        n_rows BIGINT, n_cols INTEGER, added_at TEXT)""")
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
        if path.suffix.lower() == ".csv":
            # DuckDB's own sniffer handles delimiters, quoting and types
            con.execute(f'CREATE TABLE "{name}" AS SELECT * FROM read_csv_auto(?, header=true)',
                        [str(path)])
        elif path.suffix.lower() in (".xlsx", ".xlsm"):
            header, body = _rows_from_xlsx(path)
            cols = []
            seen: dict[str, int] = {}
            for h in header:
                c = _ident(h) or "col"
                seen[c] = seen.get(c, 0) + 1
                cols.append(c if seen[c] == 1 else f"{c}_{seen[c]}")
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
        con.execute(f"DELETE FROM {CATALOGUE} WHERE table_name = ?", [name])
        con.execute(f"INSERT INTO {CATALOGUE} VALUES (?, ?, ?, ?, ?, ?)",
                    [name, title, path.name, n_rows, len(desc),
                     datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds")])
    finally:
        con.close()
    return {"table": name, "rows": n_rows, "columns": [d[0] for d in desc]}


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
            f"SELECT table_name, title, source, n_rows, n_cols, added_at "
            f"FROM {CATALOGUE} ORDER BY added_at").fetchall()
        out = []
        for t, title, src, n, ncol, at in rows:
            cols = con.execute(f'DESCRIBE "{t}"').fetchall()
            out.append({"table": t, "title": title, "source": src, "rows": n,
                        "added_at": at,
                        "columns": [{"name": c[0], "type": c[1]} for c in cols]})
        return out
    finally:
        con.close()


def schema_text() -> str:
    """The compact description a model needs to write correct SQL, with a few real
    values per column so it does not invent category spellings."""
    con = _read_con()
    try:
        parts = []
        for t in list_tables():
            lines = [f'TABLE "{t["table"]}"  ({t["rows"]} rows)  -- {t["title"]}']
            for c in t["columns"]:
                bit = f'  "{c["name"]}" {c["type"]}'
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

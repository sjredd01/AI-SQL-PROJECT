import argparse
import json
import os
import re
from typing import Any, Dict, List

import openai
from openai import OpenAI

from query import select_from_table
from db import create_connection

DATABASE = "./pythonsqlite.db"


def _build_prompt(nl_query: str) -> str:
    return (
        "Given the following natural language query, generate a single SQLite SELECT "
        "statement that answers it. Only provide the SQL statement and nothing else.\n\n"
        f"Query: {nl_query}\n\n"
        "Constraints: Use SQLite syntax. Do not modify the schema. Return a single SELECT statement."
    )


def _extract_sql(text: str) -> str:
    # Try to extract the first SELECT ...; or SELECT ... if no semicolon
    m = re.search(r"(SELECT\b[\s\S]*?);", text, flags=re.IGNORECASE)
    if m:
        return m.group(1)
    m2 = re.search(r"(SELECT\b[\s\S]*)", text, flags=re.IGNORECASE)
    return m2.group(1).strip() if m2 else text.strip()


def main(conn: Any, question: str) -> None:
    # Prefer environment variable, then fall back to auth.json
    openai.api_key = os.environ.get("OPENAI_API_KEY")
    if not openai.api_key:
        try:
            with open("auth.json", "r") as f:
                auth = json.load(f)
            # support either `openai_api_key` or `api_key` fields
            openai.api_key = auth.get("openai_api_key") or auth.get("api_key")
        except FileNotFoundError:
            print("auth.json not found and OPENAI_API_KEY not set; set your OpenAI API key in auth.json or the env var")
            return

    if not openai.api_key:
        print("OpenAI API key not found in environment or auth.json")
        return

    prompt = _build_prompt(question)

    try:
        # Use the new OpenAI client API (openai>=1.0.0)
        # Ensure the client sees the API key (it will read OPENAI_API_KEY env var).
        os.environ.setdefault("OPENAI_API_KEY", openai.api_key or "")
        client = OpenAI()
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=512,
        )
    except Exception as e:
        print("OpenAI request failed:", e)
        return

    # Response shape: resp.choices[0].message.content
    content = ""
    try:
        content = resp.choices[0].message.content
    except Exception:
        # fallback for other shapes
        try:
            content = resp.choices[0].text
        except Exception:
            content = str(resp)
    sql = _extract_sql(content)

    # Basic safety check: only allow SELECT statements
    if not re.match(r"^\s*SELECT\b", sql, flags=re.IGNORECASE):
        print("Generated SQL is not a SELECT statement; aborting.\nGenerated:\n", sql)
        return

    print("Executing SQL:\n", sql)
    try:
        # For convenience, we attempt to parse a simple table name heuristically.
        # Here we run the SQL directly using the provided connection.
        rows = select_from_table(conn, table=f"({sql})", columns="*")
    except Exception:
        # Fallback: execute raw SQL via the connection
        cur = conn.cursor()
        cur.execute(sql)
        cols = [d[0] for d in cur.description] if cur.description else []
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]

    print("Results:")
    for r in rows:
        print(json.dumps(r, default=str))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", type=str, default="natural language query")
    args = parser.parse_args()
    conn = create_connection(DATABASE)

    main(conn, question=args.query)
# AI-SQL-Project

Small project that converts natural language queries into SQL and executes them against a local SQLite database.

## Layout

- `main.py` - entrypoint; reads `auth.json` for OpenAI API key and (intended) to call the OpenAI API and run queries.
- `schema.py` - contains the database schema as a Python module (SCHEMA_SQL) and helpers for writing it to `schema.sql`.
- `requirements.txt` - runtime dependencies (OpenAI python client).

## Setup

1. Create and activate a Python virtual environment (macOS / zsh):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create an `auth.json` in the project root with your OpenAI API key (do not commit this file):

```json
{
  "api_key": "sk-..."
}
```

4. (Optional) Initialize the database if needed. The code references `pythonsqlite.db` by default; create or migrate as required for your workflow.

## Running

Run the main script with a natural language query:

```bash
python main.py --query "List members who joined this year"
```

Currently `main.py` contains a TODO where the OpenAI prompt and request should be implemented. After implementing that, the script should call OpenAI, receive a SQL string, execute it against the SQLite database via `db.create_connection`/`query.select_from_table`, and print results.

## Troubleshooting

- Pylance shows `Import 'openai' could not be resolved`:

  - Ensure VS Code Python interpreter is set to the project venv: select `/path/to/project/.venv/bin/python` in the Command Palette (Python: Select Interpreter).
  - Restart VS Code or reload the window so Pylance updates.

- pip build errors during install:
  - Upgrade pip, setuptools, and wheel inside the venv:

```bash
pip install --upgrade pip setuptools wheel
```

- macOS Xcode license prompt when running Python:
  - If you see an Xcode license message when running Python in the terminal, accept it with:

```bash
sudo xcodebuild -license
```

## Next steps (recommended)

- Implement the OpenAI call in `main.py` and add unit tests for the SQL generation/DB execution path.
- Add `.gitignore` (if not already present) to exclude `.venv`, `auth.json`, and `schema.sql`.

If you'd like, I can implement the OpenAI request flow in `main.py` now and add a `.gitignore`. Let me know which you'd prefer.

## Seeding the database

This project includes a convenience script to create and seed a SQLite database at `pythonsqlite.db` in the project root.

Script: `scripts/seed_db.py`

Usage examples:

- Seed with defaults (1 gym, 2 members):

```bash
python scripts/seed_db.py
```

- Seed a larger dataset and write the converted schema to `schema.sqlite.sql`:

```bash
python scripts/seed_db.py --gyms 2 --members-per-gym 5 --machines-per-gym 3 --employees-per-gym 2 --write-schema-file
```

Options:

- `--gyms` - number of gyms to create (default 1)
- `--members-per-gym` - how many members per gym (default 2)
- `--machines-per-gym` - machines per gym (default 1)
- `--employees-per-gym` - employees per gym (default 1)
- `--start-employee-id` - starting employee_id (default 1000)
- `--no-wipe` - do not remove an existing `pythonsqlite.db` before seeding
- `--write-schema-file` - write the converted SQLite schema to `schema.sqlite.sql`

Notes:

- The project `schema.py` originally contained MySQL-style DDL; the seed script converts common MySQL constructs (AUTO_INCREMENT, ENUM, types) to SQLite-friendly equivalents. The conversion is heuristic — review `schema.sqlite.sql` if you need more exact schema semantics.
- The seed script prints counts for each table after seeding so you can verify the data.
- If you prefer to create your DB manually, you can generate `schema.sql` from `schema.py` (the module exposes helpers) or use the generated `schema.sqlite.sql`.

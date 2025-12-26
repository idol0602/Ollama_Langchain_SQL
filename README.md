# Local SQL AI Agent (LangChain + Ollama + Supabase Postgres)

A minimal local CLI agent that:
- runs an LLM locally via **Ollama**
- connects directly to **Supabase Postgres** via `DATABASE_URL`
- uses **LangChain SQL agent** to generate SQL, execute it, and explain results

## 1) Prereqs

- Python 3.10+
- Ollama installed and running
- A Supabase project with Postgres

Start Ollama and pull a model:

```bash
ollama pull qwen2.5:3b
```

## 2) Configure environment

Create `.env` based on `.env.example` and set:

- `DATABASE_URL` (Supabase Dashboard -> Project Settings -> Database -> Connection string)
- `OLLAMA_MODEL` (e.g. `qwen2.5:3b`)

Important: `SUPABASE_URL` and `SUPABASE_KEY` are for the Supabase API, not for direct SQL access.

## 3) Install dependencies

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

## 4) Run

List tables:

```bash
python main.py --tables
```

Ask a question:

```bash
python main.py "Top 10 customers by total order amount"
```

Interactive:

```bash
python main.py --interactive
```

## Safety notes

- This agent can execute SQL against your database. Use a read-only DB user if possible.
- You can restrict table access via `ALLOWED_TABLES` in `.env`.

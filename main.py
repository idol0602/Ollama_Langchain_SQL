import argparse
import os
import sys

from dotenv import load_dotenv
from rich.console import Console

from sql_agent import build_sql_agent, list_tables


console = Console()


def _bool_env(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on"}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Local SQL AI Agent (LangChain + Ollama + Supabase Postgres)")
    p.add_argument("question", nargs="?", help="Natural language question")
    p.add_argument("--tables", action="store_true", help="List available tables and exit")
    p.add_argument("--interactive", "-i", action="store_true", help="Interactive chat loop")
    return p.parse_args()


def main() -> int:
    load_dotenv()

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        console.print("[red]Missing DATABASE_URL[/red]. Create .env from .env.example and set DATABASE_URL.")
        return 2

    if _bool_env("AGENT_VERBOSE", False):
        verbose = True
    else:
        verbose = False

    args = parse_args()

    if args.tables:
        tables = list_tables(database_url)
        console.print("\n".join(tables) if tables else "(no tables found)")
        return 0

    agent = build_sql_agent(database_url=database_url, verbose=verbose)

    def ask(q: str) -> None:
        result = agent.invoke({"input": q})
        output = result.get("output") if isinstance(result, dict) else result
        console.print(output)

    if args.interactive:
        console.print("Type your question. Type 'exit' to quit.")
        while True:
            q = console.input("\n[bold cyan]You[/bold cyan]> ").strip()
            if q.lower() in {"exit", "quit", ":q"}:
                break
            if not q:
                continue
            ask(q)
        return 0

    if not args.question:
        console.print("Provide a question or use --interactive.")
        return 2

    ask(args.question)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

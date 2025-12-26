from __future__ import annotations

import os
from typing import List, Optional

from langchain_community.utilities.sql_database import SQLDatabase


def _load_llm():
    # Keep imports inside to reduce import-time failures if user hasn't installed deps yet
    from langchain_community.chat_models import ChatOllama

    model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    # Giảm độ trễ bằng cách giới hạn context và số token sinh ra
    return ChatOllama(
        model=model,
        base_url=base_url,
        temperature=0,
        num_ctx=2048,
        num_predict=256,
    )


def _allowed_tables() -> Optional[List[str]]:
    raw = os.getenv("ALLOWED_TABLES")
    if not raw:
        return None
    return [t.strip() for t in raw.split(",") if t.strip()]


def list_tables(database_url: str) -> List[str]:
    db = SQLDatabase.from_uri(database_url)
    return sorted(db.get_usable_table_names())


def build_sql_agent(database_url: str, verbose: bool = False):
    llm = _load_llm()

    include_tables = _allowed_tables()
    db = SQLDatabase.from_uri(database_url, include_tables=include_tables)

    # LangChain keeps moving some imports; handle both old/new locations.
    try:
        from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit
        from langchain_community.agent_toolkits.sql.base import create_sql_agent
    except Exception:  # pragma: no cover
        from langchain.agents.agent_toolkits.sql.toolkit import SQLDatabaseToolkit  # type: ignore
        from langchain.agents.agent_toolkits.sql.base import create_sql_agent  # type: ignore

    toolkit = SQLDatabaseToolkit(db=db, llm=llm)

    # Default agent is typically ReAct-style; works with non-function-calling models.
    agent = create_sql_agent(
        llm=llm,
        toolkit=toolkit,
        verbose=verbose,
    )

    return agent

"""Neo4j connection settings. Credentials come from environment variables or a .env file."""
import os
from pathlib import Path


def load_env(path=Path(__file__).resolve().parent.parent / ".env"):
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


_driver = None


def get_driver():
    global _driver
    if _driver is None:
        from neo4j import GraphDatabase  # imported here so tests run without the package

        load_env()
        missing = [k for k in ("NEO4J_URI", "NEO4J_USERNAME", "NEO4J_PASSWORD") if not os.environ.get(k)]
        if missing:
            raise RuntimeError(f"Missing settings: {', '.join(missing)} (add them to .env)")
        _driver = GraphDatabase.driver(
            os.environ["NEO4J_URI"],
            auth=(os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"]),
            connection_timeout=10,  # seconds; fail fast so the chat does not hang
            max_transaction_retry_time=10,
        )
    return _driver


def run_query(query, params=None):
    """Run one Cypher statement and return a list of plain dicts."""
    driver = get_driver()
    records, _, _ = driver.execute_query(query, params or {}, database_=os.environ.get("NEO4J_DATABASE") or None)
    return [r.data() for r in records]

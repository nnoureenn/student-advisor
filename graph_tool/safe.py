"""Error handling for the graph tool. No LangChain here, so it can be tested alone."""
import logging

from .queries import query_graph

log = logging.getLogger(__name__)


def safe_graph_query(query_type, name=None, query=query_graph):
    """Return the result, or {"error": ...}. Never raises."""
    try:
        return query(query_type, name)
    except ValueError as exc:  # bad input: tell the LLM exactly what was wrong
        return {"error": str(exc)}
    except Exception as exc:  # database down, wrong password, missing package
        log.exception("Graph tool failed")
        # only the exception type: full messages can contain hosts or credentials
        return {"error": f"Knowledge graph unavailable ({type(exc).__name__}). Continue without it."}

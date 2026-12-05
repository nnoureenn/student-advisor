"""The Neo4j tool as the agent sees it. Add it to the tools list in agent.py."""
from typing import Optional

from langchain_core.tools import tool

from .safe import safe_graph_query


@tool
def query_knowledge_graph(query_type: str, name: Optional[str] = None) -> dict:
    """Look up math course topics, prerequisites and learning resources.
    Use this for WHAT to study and in which order.

    query_type must be one of:
      list_topics    - all topics (no name needed)
      course_outline - subjects and topics of a course; name = "Mathematics"
      prerequisites  - what to learn before a topic; name = topic
      learning_path  - ordered steps with resources to reach a topic; name = topic
      resources      - learning resources for a topic; name = topic
      unlocks        - topics that directly need this topic; name = topic
    """
    return safe_graph_query(query_type, name)

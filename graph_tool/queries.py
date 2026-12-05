"""The graph tool. Cypher is fixed and parameterised: the LLM picks a query type and a name,
it never writes Cypher itself, so it cannot damage the database or inject code."""
from .connection import run_query

FIND_TOPIC = "MATCH (t:Topic) WHERE toLower(t.name) = toLower($name) RETURN t.name AS name"
FIND_COURSE = "MATCH (c:Course) WHERE toLower(c.name) = toLower($name) RETURN c.name AS name"
ALL_TOPICS = "MATCH (t:Topic) RETURN t.name AS name ORDER BY name"
ALL_COURSES = "MATCH (c:Course) RETURN c.name AS name ORDER BY name"

# depth = longest chain from the target. Highest depth first is a valid study order.
PREREQUISITES = """
MATCH path = (t:Topic {name: $name})-[:REQUIRES*1..10]->(p:Topic)
RETURN p.name AS topic, max(length(path)) AS depth
ORDER BY depth DESC, topic
"""
UNLOCKS = """
MATCH (next:Topic)-[:REQUIRES]->(t:Topic {name: $name})
RETURN next.name AS topic ORDER BY topic
"""
RESOURCES = """
MATCH (r:Resource)-[:TEACHES]->(t:Topic)
WHERE t.name IN $names
RETURN t.name AS topic, r.title AS title, r.type AS type, r.url AS url
ORDER BY topic, title
"""
COURSE_OUTLINE = """
MATCH (c:Course {name: $name})-[:HAS_SUBJECT]->(s:Subject)-[:HAS_TOPIC]->(t:Topic)
WITH s.name AS subject, t.name AS topic ORDER BY topic
RETURN subject, collect(topic) AS topics ORDER BY subject
"""

TOPIC_QUERIES = ("prerequisites", "learning_path", "resources", "unlocks")
QUERY_TYPES = TOPIC_QUERIES + ("course_outline", "list_topics")


def _not_found(kind, name, listing_query, run):
    return {"found": False, "message": f"No {kind} named '{name}' in the graph.",
            f"available_{kind}s": [r["name"] for r in run(listing_query)]}


def query_graph(query_type, name=None, run=run_query):
    """Return a dict. Raises ValueError for bad input; database errors propagate to the wrapper."""
    if query_type not in QUERY_TYPES:
        raise ValueError(f"query_type must be one of {', '.join(QUERY_TYPES)}")
    if query_type == "list_topics":
        return {"found": True, "topics": [r["name"] for r in run(ALL_TOPICS)]}

    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"'name' is required for {query_type}")
    name = name.strip()
    if len(name) > 100:
        raise ValueError("'name' is too long (max 100 characters)")

    if query_type == "course_outline":
        match = run(FIND_COURSE, {"name": name})
        if not match:
            return _not_found("course", name, ALL_COURSES, run)
        course = match[0]["name"]
        return {"found": True, "course": course, "subjects": run(COURSE_OUTLINE, {"name": course})}

    match = run(FIND_TOPIC, {"name": name})
    if not match:
        return _not_found("topic", name, ALL_TOPICS, run)
    topic = match[0]["name"]

    if query_type == "unlocks":
        return {"found": True, "topic": topic, "unlocks": [r["topic"] for r in run(UNLOCKS, {"name": topic})]}
    if query_type == "resources":
        return {"found": True, "topic": topic, "resources": run(RESOURCES, {"names": [topic]})}

    prerequisites = [r["topic"] for r in run(PREREQUISITES, {"name": topic})]
    if query_type == "prerequisites":
        return {"found": True, "topic": topic, "prerequisites_in_study_order": prerequisites}

    order = prerequisites + [topic]
    resources = run(RESOURCES, {"names": order})
    steps = [{"step": i, "topic": t,
              "resources": [{k: r[k] for k in ("title", "type", "url")} for r in resources if r["topic"] == t]}
             for i, t in enumerate(order, 1)]
    return {"found": True, "topic": topic, "learning_path": steps}

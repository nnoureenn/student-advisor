"""Create the knowledge graph. Safe to run twice.

    python -m graph_tool.setup_neo4j           # create or update
    python -m graph_tool.setup_neo4j --reset   # delete Course/Subject/Topic/Resource nodes first
"""
import sys

from . import data
from .connection import run_query

CONSTRAINTS = [
    "CREATE CONSTRAINT course_name IF NOT EXISTS FOR (n:Course) REQUIRE n.name IS UNIQUE",
    "CREATE CONSTRAINT subject_name IF NOT EXISTS FOR (n:Subject) REQUIRE n.name IS UNIQUE",
    "CREATE CONSTRAINT topic_name IF NOT EXISTS FOR (n:Topic) REQUIRE n.name IS UNIQUE",
    "CREATE CONSTRAINT resource_title IF NOT EXISTS FOR (n:Resource) REQUIRE n.title IS UNIQUE",
]


def build(run=run_query, reset=False):
    data.validate()
    if reset:
        run("MATCH (n) WHERE n:Course OR n:Subject OR n:Topic OR n:Resource DETACH DELETE n")
    for statement in CONSTRAINTS:
        run(statement)

    run(
        """
        UNWIND $rows AS row
        MERGE (c:Course {name: row.course})
        MERGE (s:Subject {name: row.subject})
        MERGE (c)-[:HAS_SUBJECT]->(s)
        """,
        {"rows": [{"course": c, "subject": s} for c, ss in data.COURSES.items() for s in ss]},
    )
    run(
        """
        UNWIND $rows AS row
        MERGE (s:Subject {name: row.subject})
        MERGE (t:Topic {name: row.topic})
        MERGE (s)-[:HAS_TOPIC]->(t)
        """,
        {"rows": [{"subject": s, "topic": t} for s, ts in data.SUBJECTS.items() for t in ts]},
    )
    run(
        """
        UNWIND $rows AS row
        MATCH (t:Topic {name: row.topic})
        MATCH (p:Topic {name: row.requires})
        MERGE (t)-[:REQUIRES]->(p)
        """,
        {"rows": [{"topic": t, "requires": p} for t, p in data.PREREQUISITES]},
    )
    run(
        """
        UNWIND $rows AS row
        MERGE (r:Resource {title: row.title})
        SET r.type = row.type, r.url = row.url
        WITH r, row
        UNWIND row.topics AS topic
        MATCH (t:Topic {name: topic})
        MERGE (r)-[:TEACHES]->(t)
        """,
        {"rows": [{"title": a, "type": b, "url": c, "topics": d} for a, b, c, d in data.RESOURCES]},
    )


if __name__ == "__main__":
    build(reset="--reset" in sys.argv)
    for row in run_query("MATCH (n) RETURN labels(n)[0] AS label, count(*) AS total ORDER BY label"):
        print(f"{row['label']}: {row['total']}")

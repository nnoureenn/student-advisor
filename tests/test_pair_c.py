"""Logic tests. No Neo4j server needed: the database is faked, so the Cypher is
NOT checked here. Use `python -m graph_tool.smoke_test` for that."""
import pytest

from graph_tool import data, queries, setup_neo4j
from graph_tool.safe import safe_graph_query


def fake_run(query, params=None):
    if query == queries.FIND_TOPIC:
        return [{"name": "Probability"}] if params["name"].lower() == "probability" else []
    if query == queries.ALL_TOPICS:
        return [{"name": "Probability"}]
    if query == queries.PREREQUISITES:
        return [{"topic": "Arithmetic", "depth": 2}, {"topic": "Counting Principles", "depth": 1}]
    if query == queries.RESOURCES:
        return [{"topic": "Probability", "title": "T", "type": "course", "url": "u"}]
    raise AssertionError(query)


def test_seed_data_is_valid():
    data.validate()


def test_cycle_is_rejected(monkeypatch):
    monkeypatch.setattr(data, "PREREQUISITES", data.PREREQUISITES + [("Arithmetic", "Probability")])
    with pytest.raises(ValueError, match="cycle"):
        data.validate()


def test_setup_runs_all_statements():
    seen = []
    setup_neo4j.build(run=lambda q, p=None: seen.append(q))
    assert len(seen) == len(setup_neo4j.CONSTRAINTS) + 4


def test_learning_path_order():
    steps = queries.query_graph("learning_path", " probability ", run=fake_run)["learning_path"]
    assert [s["topic"] for s in steps] == ["Arithmetic", "Counting Principles", "Probability"]
    assert steps[-1]["resources"][0]["title"] == "T"


def test_unknown_topic_lists_options():
    result = queries.query_graph("resources", "Astrology", run=fake_run)
    assert result["found"] is False and result["available_topics"] == ["Probability"]


@pytest.mark.parametrize("args", [("drop", None), ("resources", None), ("resources", 5), ("resources", "x" * 101)])
def test_graph_bad_input(args):
    assert "error" in safe_graph_query(*args)


def test_database_failure_is_contained_and_not_leaked():
    def boom(*_):
        raise ConnectionError("password=secret")
    result = safe_graph_query("list_topics", query=boom)
    assert "unavailable" in result["error"] and "secret" not in result["error"]

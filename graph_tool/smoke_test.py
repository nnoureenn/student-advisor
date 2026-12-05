"""Run against your REAL Neo4j after setup:  python -m graph_tool.smoke_test"""
from .queries import query_graph


def main():
    path = query_graph("prerequisites", "quadratic functions")["prerequisites_in_study_order"]
    assert path.index("Arithmetic") < path.index("Algebraic Expressions") < path.index("Linear Equations"), path
    assert path.index("Functions Basics") < path.index("Linear Functions"), path
    assert query_graph("resources", "Trigonometry")["resources"][0]["title"] == "Khan Academy: Trigonometry"
    assert query_graph("unlocks", "Counting Principles")["unlocks"] == ["Probability"]
    assert len(query_graph("course_outline", "mathematics")["subjects"]) == 4
    assert len(query_graph("list_topics")["topics"]) == 13
    assert query_graph("resources", "Astrology")["found"] is False
    assert query_graph("learning_path", "Probability")["learning_path"][-1]["topic"] == "Probability"
    print("All graph queries passed.")


if __name__ == "__main__":
    main()

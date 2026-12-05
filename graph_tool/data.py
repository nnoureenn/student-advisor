"""Seed data for the knowledge graph. Edit these lists, then rerun setup_neo4j.py."""

# course -> subjects. The ML dataset (student-mat.csv) is a secondary school math course.
COURSES = {
    "Mathematics": ["Number and Algebra", "Functions", "Geometry", "Probability and Statistics"],
}

# subject -> topics
SUBJECTS = {
    "Number and Algebra": ["Arithmetic", "Algebraic Expressions", "Linear Equations", "Quadratic Equations"],
    "Functions": ["Functions Basics", "Linear Functions", "Quadratic Functions", "Exponential Functions"],
    "Geometry": ["Basic Geometry", "Trigonometry"],
    "Probability and Statistics": ["Descriptive Statistics", "Counting Principles", "Probability"],
}

# (topic, topic that must be learned first)
PREREQUISITES = [
    ("Algebraic Expressions", "Arithmetic"),
    ("Linear Equations", "Algebraic Expressions"),
    ("Quadratic Equations", "Linear Equations"),
    ("Functions Basics", "Linear Equations"),
    ("Linear Functions", "Functions Basics"),
    ("Quadratic Functions", "Linear Functions"),
    ("Quadratic Functions", "Quadratic Equations"),
    ("Exponential Functions", "Functions Basics"),
    ("Basic Geometry", "Arithmetic"),
    ("Trigonometry", "Basic Geometry"),
    ("Trigonometry", "Linear Equations"),
    ("Descriptive Statistics", "Arithmetic"),
    ("Counting Principles", "Arithmetic"),
    ("Probability", "Counting Principles"),
    ("Probability", "Algebraic Expressions"),
]

# (title, type, url, [topics it teaches])
RESOURCES = [
    ("Khan Academy: Arithmetic", "course", "https://www.khanacademy.org/math/arithmetic", ["Arithmetic"]),
    ("Khan Academy: Algebra 1", "course", "https://www.khanacademy.org/math/algebra",
     ["Algebraic Expressions", "Linear Equations", "Quadratic Equations", "Functions Basics",
      "Linear Functions", "Quadratic Functions", "Exponential Functions"]),
    ("Khan Academy: Geometry", "course", "https://www.khanacademy.org/math/geometry", ["Basic Geometry"]),
    ("Khan Academy: Trigonometry", "course", "https://www.khanacademy.org/math/trigonometry", ["Trigonometry"]),
    ("Khan Academy: Statistics and Probability", "course", "https://www.khanacademy.org/math/statistics-probability",
     ["Descriptive Statistics", "Counting Principles", "Probability"]),
    ("Desmos Graphing Calculator", "interactive", "https://www.desmos.com/calculator",
     ["Linear Functions", "Quadratic Functions", "Exponential Functions"]),
    ("Seeing Theory", "interactive", "https://seeing-theory.brown.edu", ["Probability"]),
]


def validate():
    """Catch typos and prerequisite cycles before anything is written to Neo4j."""
    topics = {t for ts in SUBJECTS.values() for t in ts}
    for course, subjects in COURSES.items():
        for s in subjects:
            if s not in SUBJECTS:
                raise ValueError(f"Course {course!r} uses unknown subject {s!r}")
    for a, b in PREREQUISITES:
        for t in (a, b):
            if t not in topics:
                raise ValueError(f"Unknown topic in PREREQUISITES: {t!r}")
    for title, _, _, taught in RESOURCES:
        for t in taught:
            if t not in topics:
                raise ValueError(f"Resource {title!r} teaches unknown topic {t!r}")

    graph = {t: [b for a, b in PREREQUISITES if a == t] for t in topics}
    done, active = set(), set()

    def visit(node):
        if node in active:
            raise ValueError(f"Prerequisite cycle involving {node!r}")
        if node in done:
            return
        active.add(node)
        for nxt in graph[node]:
            visit(nxt)
        active.remove(node)
        done.add(node)

    for t in topics:
        visit(t)

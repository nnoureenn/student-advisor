# Student Performance Advisor

LangGraph agent with an ML regression tool, a ChromaDB tool and a Neo4j tool.

## Setup
1. python -m venv venv
2. Activate it: .\venv\Scripts\Activate.ps1
3. pip install -r requirements.txt
4. Copy .env.example to .env and put in your own Google API key and Neo4j credentials

Run all commands from the top folder, because file paths are relative.

## ML tool (Pair A)
- python train.py: trains the model and saves ml_tool/model.joblib and ml_tool/features.joblib
- python ml_tool/predict.py: quick test of the prediction function
- python test_tool.py: tests the LangGraph tool, including an invalid value
- python agent.py: runs one built-in test question through the agent (all three tools are connected)

Dataset: UCI Student Performance (data/student-mat.csv). Target: final grade G3 (0 to 20).

## ChromaDB tool and agent interface (Pair B)

The vector tool searches short study-guide texts by meaning (semantic search).

Build the database (run this once, and again whenever you add or edit a file in docs/):
- python vector_tool/build_db.py: reads every .txt file in docs/, splits each into chunks at blank lines (one paragraph = one chunk), embeds them with Chroma's default model and stores them in chroma_db/. Each chunk keeps its source file name. Re-running is safe: chunk ids are filename_number, so existing chunks are overwritten, not duplicated.
- python vector_tool/search_test.py: quick test of the search with no agent
- python test_vector_tool.py: tests the LangGraph tool directly, including an empty query

The tool only returns passages with a distance of 1.0 or less (smaller means more similar). If nothing is close enough, it returns an empty list and a note, and the agent tells the user it has no advice on that topic.

Run the agent as a chat:
- python cli.py: type questions, and type quit to exit. The conversation is remembered between messages. The iteration limit (5) applies to each message. Every iteration prints its number, the selected action, the tool input and the tool output.

- streamlit run gui.py: opens the same agent as a chat window in the browser (localhost:8501). Each answer has an "Agent steps" box that shows the tools called, their results and the number of iterations used.

Run the tests (these call Gemini, so a valid .env is needed):
- python run_tests.py: runs 12 scripted cases (missing information, invalid input, tools alone and together, weak match, off-topic, follow-up, what-if, graph questions) and saves the full log to test_logs.txt. It overwrites the file on every run.
- python run_limit_test.py: lowers the iteration limit to 1 for this run only, to show the "iteration limit reached" path, and saves the log to test_logs_limit.txt


## Neo4j tool and architecture (Pair C)

Create a Neo4j Aura instance at https://console.neo4j.io, download its credentials file and copy the
values into .env. Add NEO4J_DATABASE too if the file lists one.

- python -m graph_tool.setup_neo4j: loads the math course graph (safe to run twice)
- python -m graph_tool.smoke_test: checks the real queries; expect "All graph queries passed."
- python -m pytest tests -q: logic tests with a fake database, no server needed

Graph model:

    (Course)-[:HAS_SUBJECT]->(Subject)-[:HAS_TOPIC]->(Topic)
    (Topic)-[:REQUIRES]->(Topic)
    (Resource)-[:TEACHES]->(Topic)

The tool (graph_tool/tool.py) returns {"error": ...} instead of crashing when the input is bad or
Neo4j is unreachable. Architecture diagram: docs/architecture.png (source: docs/architecture.mmd).

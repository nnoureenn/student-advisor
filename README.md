# Student Performance Advisor

LangGraph agent with an ML regression tool, a ChromaDB tool and a Neo4j tool.

## Setup
1. python -m venv venv
2. Activate it: .\venv\Scripts\Activate.ps1
3. pip install -r requirements.txt
4. Copy .env.example to .env and put your own Google API key in it

Run all commands from the top folder, because file paths are relative.

## ML tool (Pair A)
- python train.py: trains the model and saves ml_tool/model.joblib and ml_tool/features.joblib
- python ml_tool/predict.py: quick test of the prediction function
- python test_tool.py: tests the LangGraph tool, including an invalid value
- python agent.py: runs one built-in test question through the agent (ML and ChromaDB tools)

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

Run the tests (these call Gemini, so a valid .env is needed):
- python run_tests.py: runs 9 scripted cases (missing information, invalid input, each tool alone, both tools together, weak match, off-topic, follow-up, what-if) and saves the full log to test_logs.txt. It overwrites the file on every run.
- python run_limit_test.py: lowers the iteration limit to 1 for this run only, to show the "iteration limit reached" path, and saves the log to test_logs_limit.txt
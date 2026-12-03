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
- python agent.py: runs the agent (currently with the ML tool only)

Dataset: UCI Student Performance (data/student-mat.csv). Target: final grade G3 (0 to 20).
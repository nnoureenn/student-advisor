import sys
import agent
from agent import app, get_text


class Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for stream in self.streams:
            stream.write(data)

    def flush(self):
        for stream in self.streams:
            stream.flush()


agent.MAX_ITERATIONS = 1

question = ("Studytime 2, 0 failures, 4 absences, freetime 3, goout 3, health 3, famrel 4, "
            "G1 25. Predict my final grade.")

with open("test_logs_limit.txt", "w", encoding="utf-8") as log_file:
    original = sys.stdout
    sys.stdout = Tee(original, log_file)
    try:
        print("##### 8. Iteration limit reached (MAX_ITERATIONS set to 1 for this test) #####")
        print(f"\nYou: {question}")
        result = app.invoke({"messages": [("user", question)], "iterations": 0})
        print(f"\nAdvisor: {get_text(result['messages'][-1])}")
        print("iterations:", result["iterations"])
    finally:
        sys.stdout = original
import sys
from agent import app, get_text


class Tee:
    """Sends everything printed to both the screen and the log file."""
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for stream in self.streams:
            stream.write(data)

    def flush(self):
        for stream in self.streams:
            stream.flush()


cases = [
    ("1. Missing information", ["Predict my final grade."]),
    ("2. Invalid input (G1 = 25)", [
        "Studytime 2, 0 failures, 4 absences, freetime 3, goout 3, health 3, famrel 4, "
        "G1 25. Predict my final grade."]),
    ("3. Vector tool only", ["How can I avoid distractions while studying?"]),
    ("4. Both tools in one request", [
        "Studytime 2, 0 failures, 4 absences, freetime 3, goout 3, health 3, famrel 4, "
        "G1 12. Predict my final grade and give me tips to improve it."]),
    ("5. Weak match", ["How can I stay motivated to learn a new language?"]),
    ("6. Off-topic", ["How do I cook pasta?"]),
    ("7. Follow-up after missing information", [
        "Predict my final grade. Studytime 2 and G1 12.",
        "failures 0, absences 3, freetime 3, goout 4, health 5, famrel 4"]),
    ("9. What-if scenario", [
        "Studytime 2, 0 failures, 4 absences, freetime 3, goout 3, health 3, famrel 4, "
        "G1 12. What would my grade be if I studied more, at level 4?"]),
    ("10. Graph tool only", ["What should I learn before Probability, and with which resources?"]),
    ("11. Topic not in the graph", ["What are the prerequisites for Astrology?"]),
    ("12. Several tools", [
        "I am weak in Quadratic Functions. In what order should I study, and how should I "
        "prepare for the exam?"]),
    ("13. All three tools", [
        "Studytime 2, 0 failures, 4 absences, freetime 3, goout 3, health 3, famrel 4, "
        "G1 12. I'm weak in Quadratic Functions. Predict my grade, tell me the study order, "
        "and how to prepare for the exam."]),    
]

with open("test_logs.txt", "w", encoding="utf-8") as log_file:
    original = sys.stdout
    sys.stdout = Tee(original, log_file)
    try:
        for title, questions in cases:
            print(f"\n##### {title} #####")
            messages = []
            for question in questions:
                print(f"\nYou: {question}")
                messages.append(("user", question))
                try:
                    result = app.invoke({"messages": messages, "iterations": 0})
                except Exception as e:
                    print(f"\nAgent error: {e}")
                    break
                messages = result["messages"]
                print(f"\nAdvisor: {get_text(messages[-1])}")
    finally:
        sys.stdout = original
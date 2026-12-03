from langchain_core.tools import tool
from ml_tool.predict import predict_performance

RANGES = {
    "studytime": (1, 4), "failures": (0, 3), "absences": (0, 75),
    "freetime": (1, 5), "goout": (1, 5), "health": (1, 5), "famrel": (1, 5),
    "G1": (0, 20),
}

@tool
def predict_student_grade(studytime: int, failures: int, absences: int, freetime: int,
                          goout: int, health: int, famrel: int, G1: int) -> dict:
    """Predict a student's final grade (G3, scale 0-20) from their academic and lifestyle data.

    Use this when the user gives student information, or asks a "what if" question about
    changing study habits. Inputs:
    - studytime: weekly study time, 1 (<2h) to 4 (>10h)
    - failures: number of past class failures (0-3)
    - absences: number of school absences (0-75)
    - freetime, goout, health, famrel: ratings from 1 (very low) to 5 (very high)
    - G1: first-period grade (0-20)
    """
    inputs = {"studytime": studytime, "failures": failures, "absences": absences,
              "freetime": freetime, "goout": goout, "health": health,
              "famrel": famrel, "G1": G1}
    for name, (low, high) in RANGES.items():
        if not low <= inputs[name] <= high:
            return {"error": f"{name} must be between {low} and {high}, got {inputs[name]}"}
    try:
        return predict_performance(**inputs)
    except Exception as e:
        return {"error": f"Prediction failed: {e}"}
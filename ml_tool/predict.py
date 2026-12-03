import joblib
import pandas as pd

model = joblib.load("ml_tool/model.joblib")
features = joblib.load("ml_tool/features.joblib")


def predict_performance(studytime, failures, absences, freetime, goout, health, famrel, G1):
    student = pd.DataFrame([[studytime, failures, absences, freetime, goout, health, famrel, G1]],
                           columns=features)
    prediction = model.predict(student)[0]
    return {"predicted_final_grade": round(float(prediction), 1)}


if __name__ == "__main__":
    print(predict_performance(2, 0, 4, 3, 3, 3, 4, 10))
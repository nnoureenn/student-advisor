import joblib

model = joblib.load("ml_tool/model.joblib")
features = joblib.load("ml_tool/features.joblib")

for name, weight in zip(features, model.coef_):
    print(name, round(weight, 3))
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

df = pd.read_csv("data/student-mat.csv", sep=";")

features = ["studytime", "failures", "absences", "freetime", "goout", "health", "famrel", "G1"]
X = df[features]
y = df["G3"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(X_train.shape, X_test.shape)

model = LinearRegression()
model.fit(X_train, y_train)

predictions = model.predict(X_test)
print(predictions[:5])
print(y_test.values[:5])

print("MAE:", mean_absolute_error(y_test, predictions))
print("R2:", r2_score(y_test, predictions))

joblib.dump(model, "ml_tool/model.joblib")
joblib.dump(features, "ml_tool/features.joblib")
print("Saved!")
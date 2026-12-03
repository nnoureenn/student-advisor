import pandas as pd

df = pd.read_csv("data/student-mat.csv", sep=";")
print(df.shape)
print(df.columns.tolist())
print(df[["studytime", "failures", "absences", "G3"]].head())
print(df["G3"].describe())
print(df["absences"].min(), df["absences"].max())

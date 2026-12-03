from ml_tool.tool import predict_student_grade

print(predict_student_grade.name)
print(predict_student_grade.invoke({
    "studytime": 2, "failures": 0, "absences": 4,
    "freetime": 3, "goout": 3, "health": 3, "famrel": 4, "G1": 10
}))

print(predict_student_grade.invoke({
    "studytime": 2, "failures": 0, "absences": 4,
    "freetime": 3, "goout": 3, "health": 3, "famrel": 4, "G1": 25
}))
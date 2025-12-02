
student_scores = {
    "maths": 90,
    "science": 85,
    "python": 90
}

print(student_scores)

print("Maths:", student_scores["maths"])
print("Science:", student_scores["science"])
print("Python:", student_scores["python"])



average = sum(student_scores.values()) / len(student_scores)
average = round(average, 2)
print("Average score:", average)


student_scores["average"] = average

print(student_scores)
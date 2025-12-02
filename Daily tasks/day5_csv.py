import csv

students = [
    ["name", "age", "mark"],
    ["Naveen", 24, 95],
    ["Arun", 22, 88],
    ["Ravi", 23, 90]
]

# with open("students.csv", "w", newline="") as f:
#     writer = csv.writer(f)
#     writer.writerows(students)

with open("students.csv") as f: #f is just file , we can use anything
    reader = csv.reader(f)
    for row in reader:
        print(row)

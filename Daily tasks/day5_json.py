import json

phonebook = {
    "Naveen": "9000001111",
    "Arun": "8888888888",
    "Ravi": "7777777777"
}

with open("phonebook.json", "w") as f:
    json.dump(phonebook, f)

with open("phonebook.json") as f:
    data = json.load(f)

name = input("Enter name: ")

if name in data:
    print(data[name])
else:
    print("Not found")
    

person = {
    "name": "naveen",
    "age": 24,
    "place": "chennai",
    "fav_color": "black",
    "program": "python",
    "work": "data science",
    "learning": "full stack"
}

print(person)


print("***"*10)
print("Name:", person["name"])
print("Age:", person["age"])
print("Place:", person["place"])
print("***"*10)


print("Get method (safe):")
print(person.get("fav_color"))
print(person.get("agee", "not found"))

print("***"*10)

person["hobby"] = "eat, sleep, read"
print(person)

print("***"*10)

print("Updating Values")
person["age"] = 25
person["fav_color"] = "blue"
print(person)

print("***"*10)

print("Deleting Keys")

# pop() method
removed = person.pop("hobby")
print("Removed (pop):", removed)
print(person)

print("***"*10)


del person["program"]
print("After del program:", person)

# popitem()
key, value = person.popitem()
print("popitem removed:", key, "=", value)
print(person)

print("***"*10)

print("Dictionary Views")
print("Keys:", person.keys())
print("Values:", person.values())
print("Items:", person.items())




print("***"*10)

print("Loop through Dictionary")

print("Keys:")
for key in person:
    print(key)
print("***"*10)

print("Values:")
for value in person.values():
    print(value)
print("***"*10)

print("Keys + Values:")
for key, value in person.items():
    print(key, " ===== ", value)


print("***"*10)



print("update() Method")
person.update({"age": 26, "learning": "DevOps"})
print(person)

print("***"*10)
 
print("Membership Check")
print("name in person?", "name" in person)
print("salary in person?", "salary" in person)

print("***"*10)

print("Copying Dictionary")
new_person = person.copy()
print("Copied dict:", new_person)
print("***"*10)

print("\n10) Nested Dictionary Example")

nested = {
    "person1": person,
    "skills": {
        "python": True,
        "javascript": False,
        "react": False
    }
}

print(nested)

print("***"*10)

print("Python Skill:", nested["skills"]["python"])

print("***"*10)
 
print("clear() Method")
temp = {"a": 1, "b": 2}
print("Before clear:", temp)
temp.clear()
print("After clear:", temp)


print("***"*10)


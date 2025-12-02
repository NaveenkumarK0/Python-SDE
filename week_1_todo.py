import json
import sys
import os

FILE = "task.json"

def load():
    if os.path.exists(FILE):
        with open(FILE) as f:
            return json.load(f)
    return {"task": "", "status": "pending"}

def save(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=2)

def add_task(text):
    data = {"task": text, "status": "pending"} #- everytime overwrite the file
    save(data)
    print("Task added") #append the data 

def show_task():
    data = load()
    print(data)

def mark_done():
    data = load()
    data["status"] = "done"
    save(data)
    print("Task marked done")

def main():
    if len(sys.argv) < 2:
        print("Commands: add / show / done")
        return

    cmd = sys.argv[1]

    if cmd == "add":
        add_task(sys.argv[2])
    elif cmd == "show":
        show_task()
    elif cmd == "done":
        mark_done()
    else:
        print("Unknown command")

main()


# python3 week_1_todo.py add "Buy groceries"

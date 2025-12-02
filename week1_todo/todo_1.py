# Hands on/week1_todo/todo_1.py
import sys
import json
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "tasksingle.json")


class Task:
    def __init__(self, task_id, description, status="pending", priority="medium", due_date=None):
        self.id = task_id
        self.description = description
        self.status = status
        self.priority = priority
        self.due_date = due_date

    def to_dict(self):
        return {
            "id": self.id,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "due_date": self.due_date,
        }

    @staticmethod
    def from_dict(data):
        return Task(
            task_id=data["id"],
            description=data["description"],
            status=data.get("status", "pending"),
            priority=data.get("priority", "medium"),
            due_date=data.get("due_date", None),
        )

def load_tasks():
    if not os.path.exists(FILE_PATH):
        return []

    try:
        with open(FILE_PATH, "r") as f:
            data = json.load(f)
    except json.JSONDecodeError:
        return []

    return [Task.from_dict(item) for item in data]


def save_tasks(tasks):
    with open(FILE_PATH, "w") as f:
        json.dump([t.to_dict() for t in tasks], f, indent=4)


def generate_new_id(tasks):
    if not tasks:
        return 1
    return max(t.id for t in tasks) + 1


def add_task(description, priority="medium", due_date=None):
    tasks = load_tasks()
    task_id = generate_new_id(tasks)

    new_task = Task(task_id, description, "pending", priority, due_date)
    tasks.append(new_task) #appending to existing tasks
    save_tasks(tasks)

    print(f"Task added with ID {task_id}")


def list_tasks():
    tasks = load_tasks()

    if not tasks:
        print("No tasks found.")
        return

    for t in tasks:
        print(f"[{t.id}] {t.description} | {t.status} | priority={t.priority} | due={t.due_date}")


def mark_done(task_id):
    tasks = load_tasks()
    for t in tasks:
        if t.id == task_id:
            t.status = "done"
            save_tasks(tasks)
            print("Task marked as done.")
            return

    print("Task ID not found.")


def delete_task(task_id):
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t.id != task_id]

    if len(new_tasks) == len(tasks):
        print("Task ID not found.")
        return

    save_tasks(new_tasks)
    print("Task deleted.")


def update_task(task_id, new_description=None, new_priority=None, new_due=None):
    tasks = load_tasks()
    for t in tasks:
        if t.id == task_id:
            if new_description:
                t.description = new_description
            if new_priority:
                t.priority = new_priority
            if new_due:
                t.due_date = new_due

            save_tasks(tasks)
            print("Task updated.")
            return

    print("Task ID not found.")


def handle():
    if len(sys.argv) < 2:
        print("Usage: python todo.py [command] [arguments]")
        return

    command = sys.argv[1]

    if command == "add":
        if len(sys.argv) < 3:
            print("Usage: python todo.py add \"Task description\"")
            return

        description = sys.argv[2]
        priority = "medium"
        due = None

        if "--priority" in sys.argv:
            i = sys.argv.index("--priority")
            if i + 1 < len(sys.argv):
                priority = sys.argv[i + 1]

        if "--due" in sys.argv:
            i = sys.argv.index("--due")
            if i + 1 < len(sys.argv):
                due = sys.argv[i + 1]

        add_task(description, priority, due)

    elif command == "list":
        list_tasks()

    elif command == "done":
        if len(sys.argv) < 3:
            print("Usage: python todo.py done <id>")
            return
        mark_done(int(sys.argv[2]))

    elif command == "delete":
        if len(sys.argv) < 3:
            print("Usage: python todo.py delete <id>")
            return
        delete_task(int(sys.argv[2]))

    elif command == "update":
        if len(sys.argv) < 4:
            print("Usage: python todo.py update <id> \"new description\"")
            return

        task_id = int(sys.argv[2])
        new_description = sys.argv[3]

        priority = None
        due = None

        if "--priority" in sys.argv:
            i = sys.argv.index("--priority")
            priority = sys.argv[i + 1]

        if "--due" in sys.argv:
            i = sys.argv.index("--due")
            due = sys.argv[i + 1]

        update_task(task_id, new_description, priority, due)

    else:
        print("Unknown command:", command)





if __name__ == "__main__":
    handle()

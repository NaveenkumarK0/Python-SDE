# task_manager.py
from storage import load_tasks, save_tasks
from models import Task


def generate_new_id(tasks):
    if not tasks:
        return 1
    return max(t.id for t in tasks) + 1


def add_task(description, priority="medium", due_date=None):
    tasks = load_tasks()
    task_id = generate_new_id(tasks)
    new_task = Task(task_id, description, "pending", priority, due_date)
    tasks.append(new_task)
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

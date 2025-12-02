# storage.py
import json
import os
from models import Task

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "tasks.json")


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

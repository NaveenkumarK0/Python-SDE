# models.py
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

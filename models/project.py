from datetime import datetime



class Project:
    _id_counter = 1

    def __init__(self, title, description="", due_date="", owner="", project_id=None):
        due_date = (due_date or "").strip()
        if due_date:
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Due date must be in YYYY-MM-DD format")
        self.title = title.strip()
        self.description = description
        self.due_date = due_date
        self.owner = owner
        self.task_ids = []
        if project_id is not None:
            self.id = project_id
            if project_id >= Project._id_counter:
                Project._id_counter = project_id + 1
        else:
            self.id = Project._id_counter
            Project._id_counter += 1

    def add_task(self, task_id):
        if task_id not in self.task_ids:
            self.task_ids.append(task_id)

    def remove_task(self, task_id):
        if task_id in self.task_ids:
            self.task_ids.remove(task_id)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "owner": self.owner,
            "task_ids": self.task_ids,
        }

    @classmethod
    def from_dict(cls, data):
        p = cls(
            data["title"],
            data.get("description", ""),
            data.get("due_date", ""),
            data.get("owner", ""),
            project_id=data["id"],
        )
        p.task_ids = data.get("task_ids", [])
        return p

    def __str__(self):
        due = f" (due {self.due_date})" if self.due_date else ""
        return f"{self.title}{due} — owner: {self.owner}, {len(self.task_ids)} task(s)"

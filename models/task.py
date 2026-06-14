class Task:
    _id_counter = 1

    def __init__(self, title, project_ids=None, assigned_to="", status="pending", task_id=None):
        if status not in ("pending", "in_progress", "complete"):
            raise ValueError("Status must be one of: pending, in_progress, complete")
        self.title = title.strip()
        # accept a single int for convenience; always stored as a list
        if project_ids is None:
            self.project_ids = []
        elif isinstance(project_ids, int):
            self.project_ids = [project_ids]
        else:
            self.project_ids = list(project_ids)
        self.assigned_to = assigned_to.strip()
        self.status = status
        if task_id is not None:
            self.id = task_id
            if task_id >= Task._id_counter:
                Task._id_counter = task_id + 1
        else:
            self.id = Task._id_counter
            Task._id_counter += 1

    def add_project_id(self, project_id):
        """Link this task to an additional project."""
        if project_id not in self.project_ids:
            self.project_ids.append(project_id)

    def remove_project_id(self, project_id):
        """Unlink this task from a project."""
        if project_id in self.project_ids:
            self.project_ids.remove(project_id)

    def mark_complete(self):
        self.status = "complete"

    def mark_in_progress(self):
        self.status = "in_progress"

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "project_ids": self.project_ids,
            "assigned_to": self.assigned_to,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data):
        # support legacy JSON that stored a single project_id
        project_ids = data.get("project_ids") or (
            [data["project_id"]] if "project_id" in data else []
        )
        return cls(
            data["title"],
            project_ids,
            data.get("assigned_to", ""),
            data.get("status", "pending"),
            task_id=data["id"],
        )

    def __str__(self):
        assigned = f" → {self.assigned_to}" if self.assigned_to else ""
        return f"[{self.status.upper()}] {self.title}{assigned}"


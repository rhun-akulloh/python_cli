from models.person import Person


class User(Person):
    _id_counter = 1

    def __init__(self, name, email="", user_id=None):
        super().__init__(name, email)
        if user_id is not None:
            self.id = user_id
            if user_id >= User._id_counter:
                User._id_counter = user_id + 1
        else:
            self.id = User._id_counter
            User._id_counter += 1
        self.project_ids = []

    def add_project(self, project_id):
        if project_id not in self.project_ids:
            self.project_ids.append(project_id)

    def remove_project(self, project_id):
        if project_id in self.project_ids:
            self.project_ids.remove(project_id)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "project_ids": self.project_ids,
        }

    @classmethod
    def from_dict(cls, data):
        u = cls(data["name"], data.get("email", ""), user_id=data["id"])
        u.project_ids = data.get("project_ids", [])
        return u

    def __str__(self):
        email_part = f" <{self.email}>" if self.email else ""
        return f"{self.name}{email_part} — {len(self.project_ids)} project(s)"


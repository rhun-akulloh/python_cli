import json
import os

from models.user import User
from models.project import Project
from models.task import Task

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

_USERS_FILE = "users.json"
_PROJECTS_FILE = "projects.json"
_TASKS_FILE = "tasks.json"


def _path(filename):
    return os.path.join(DATA_DIR, filename)


def _load_raw(filename):
    os.makedirs(DATA_DIR, exist_ok=True)
    path = _path(filename)
    if not os.path.exists(path):
        return []
    try:
        with open(path) as fh:
            data = json.load(fh)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, IOError) as e:
        print(f"Warning: could not read {filename}: {e}")
        return []


def _save_raw(filename, data):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(_path(filename), "w") as fh:
        json.dump(data, fh, indent=2)


class Store:
    def __init__(self):
        raw_users = _load_raw(_USERS_FILE)
        raw_projects = _load_raw(_PROJECTS_FILE)
        raw_tasks = _load_raw(_TASKS_FILE)

        self._users = {d["id"]: User.from_dict(d) for d in raw_users}
        self._projects = {d["id"]: Project.from_dict(d) for d in raw_projects}
        self._tasks = {d["id"]: Task.from_dict(d) for d in raw_tasks}

    def _persist(self):
        _save_raw(_USERS_FILE, [u.to_dict() for u in self._users.values()])
        _save_raw(_PROJECTS_FILE, [p.to_dict() for p in self._projects.values()])
        _save_raw(_TASKS_FILE, [t.to_dict() for t in self._tasks.values()])

    # ---- Users ----

    def get_user_by_name(self, name):
        target = name.strip().lower()
        for user in self._users.values():
            if user.name.lower() == target:
                return user
        return None

    def get_all_users(self):
        return list(self._users.values())

    def add_user(self, name, email=""):
        if self.get_user_by_name(name):
            raise ValueError(f"User '{name}' already exists")
        user = User(name, email)
        self._users[user.id] = user
        self._persist()
        return user

    def delete_user(self, name):
        user = self.get_user_by_name(name)
        if not user:
            raise ValueError(f"User '{name}' not found")
        for pid in list(user.project_ids):
            self._delete_project_by_id(pid)
        del self._users[user.id]
        self._persist()
        return user

    # ---- Projects ----

    def get_project_by_title(self, title):
        target = title.strip().lower()
        for project in self._projects.values():
            if project.title.lower() == target:
                return project
        return None

    def get_all_projects(self):
        return list(self._projects.values())

    def get_user_projects(self, user_name):
        user = self.get_user_by_name(user_name)
        if not user:
            return []
        return [self._projects[pid] for pid in user.project_ids if pid in self._projects]

    def add_project(self, user_name, title, description="", due_date=""):
        user = self.get_user_by_name(user_name)
        if not user:
            raise ValueError(f"User '{user_name}' not found")
        if self.get_project_by_title(title):
            raise ValueError(f"Project '{title}' already exists")
        project = Project(title, description, due_date, user.name)
        self._projects[project.id] = project
        user.add_project(project.id)
        self._persist()
        return project

    def _delete_project_by_id(self, project_id):
        """Remove a project and orphan-clean its tasks (no persist)."""
        project = self._projects.get(project_id)
        if not project:
            return
        for tid in list(project.task_ids):
            task = self._tasks.get(tid)
            if task:
                task.remove_project_id(project_id)
                # delete task only if it no longer belongs to any project
                if not task.project_ids:
                    del self._tasks[tid]
        del self._projects[project_id]

    def delete_project(self, title):
        project = self.get_project_by_title(title)
        if not project:
            raise ValueError(f"Project '{title}' not found")
        owner = self.get_user_by_name(project.owner)
        if owner:
            owner.remove_project(project.id)
        self._delete_project_by_id(project.id)
        self._persist()
        return project

    # ---- Tasks ----

    def _get_task_globally(self, task_title):
        """Find a task by title across all projects."""
        target = task_title.strip().lower()
        for task in self._tasks.values():
            if task.title.lower() == target:
                return task
        return None

    def get_task_by_title(self, project_title, task_title):
        """Find a task by title within a specific project."""
        project = self.get_project_by_title(project_title)
        if not project:
            return None
        target = task_title.strip().lower()
        for tid in project.task_ids:
            task = self._tasks.get(tid)
            if task and task.title.lower() == target:
                return task
        return None

    def get_project_tasks(self, project_title):
        project = self.get_project_by_title(project_title)
        if not project:
            return []
        return [self._tasks[tid] for tid in project.task_ids if tid in self._tasks]

    def add_task(self, project_title, title, assigned_to=""):
        """Create a new task and link it to the given project."""
        project = self.get_project_by_title(project_title)
        if not project:
            raise ValueError(f"Project '{project_title}' not found")
        if self.get_task_by_title(project_title, title):
            raise ValueError(f"Task '{title}' already exists in project '{project_title}'")
        task = Task(title, project.id, assigned_to)
        self._tasks[task.id] = task
        project.add_task(task.id)
        self._persist()
        return task

    def link_task(self, project_title, task_title):
        """Link an existing task to an additional project (many-to-many)."""
        project = self.get_project_by_title(project_title)
        if not project:
            raise ValueError(f"Project '{project_title}' not found")
        task = self._get_task_globally(task_title)
        if not task:
            raise ValueError(f"Task '{task_title}' not found")
        if task.id in project.task_ids:
            raise ValueError(f"Task '{task_title}' is already linked to project '{project_title}'")
        task.add_project_id(project.id)
        project.add_task(task.id)
        self._persist()
        return task

    def complete_task(self, project_title, task_title):
        task = self.get_task_by_title(project_title, task_title)
        if not task:
            raise ValueError(f"Task '{task_title}' not found in project '{project_title}'")
        task.mark_complete()
        self._persist()
        return task

    def delete_task(self, project_title, task_title):
        """Unlink a task from a project; delete the task if it becomes orphaned."""
        project = self.get_project_by_title(project_title)
        if not project:
            raise ValueError(f"Project '{project_title}' not found")
        task = self.get_task_by_title(project_title, task_title)
        if not task:
            raise ValueError(f"Task '{task_title}' not found in project '{project_title}'")
        project.remove_task(task.id)
        task.remove_project_id(project.id)
        if not task.project_ids:
            del self._tasks[task.id]
        self._persist()
        return task

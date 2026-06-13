import json

import pytest

from models.user import User
from models.project import Project
from models.task import Task
from utils.storage import Store, _TASKS_FILE, _path


@pytest.fixture(autouse=True)
def reset_id_counters():
    User._id_counter = 1
    Project._id_counter = 1
    Task._id_counter = 1
    yield


@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr("utils.storage.DATA_DIR", str(tmp_path))
    return tmp_path


def test_store_persists_and_reloads_data(data_dir):
    store = Store()
    store.add_user("Alice", "alice@example.com")
    store.add_project("Alice", "My App", "A CLI tool", "2025-12-31")
    store.add_task("My App", "Write tests", "Alice")

    reloaded = Store()
    user = reloaded.get_user_by_name("Alice")
    project = reloaded.get_project_by_title("My App")
    task = reloaded.get_task_by_title("My App", "Write tests")

    assert user.email == "alice@example.com"
    assert project.description == "A CLI tool"
    assert task.assigned_to == "Alice"
    assert task.status == "pending"


def test_store_handles_missing_files(data_dir):
    store = Store()
    assert store.get_all_users() == []
    assert store.get_all_projects() == []


def test_store_handles_corrupt_json(data_dir, capsys):
    bad_file = data_dir / "users.json"
    bad_file.write_text("{not valid json", encoding="utf-8")

    store = Store()
    captured = capsys.readouterr()

    assert store.get_all_users() == []
    assert "Warning" in captured.out
    assert "users.json" in captured.out


def test_store_cascade_delete_persists(data_dir):
    store = Store()
    store.add_user("Alice")
    store.add_project("Alice", "P")
    store.add_task("P", "T")
    store.delete_user("Alice")

    reloaded = Store()
    assert reloaded.get_user_by_name("Alice") is None
    assert reloaded.get_project_by_title("P") is None
    assert reloaded.get_task_by_title("P", "T") is None


def test_store_loads_legacy_task_format(data_dir):
    legacy_task = [{
        "id": 1,
        "title": "Legacy Task",
        "project_id": 1,
        "assigned_to": "",
        "status": "pending",
    }]
    with open(_path(_TASKS_FILE), "w", encoding="utf-8") as fh:
        json.dump(legacy_task, fh)

    store = Store()
    task = next(iter(store._tasks.values()))

    assert task.title == "Legacy Task"
    assert task.project_ids == [1]

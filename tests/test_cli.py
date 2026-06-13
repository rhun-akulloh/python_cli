import pytest
from models.user import User
from models.project import Project
from models.task import Task
from utils.storage import Store
from main import build_parser, run


@pytest.fixture(autouse=True)
def reset_id_counters():
    User._id_counter = 1
    Project._id_counter = 1
    Task._id_counter = 1
    yield


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr("utils.storage.DATA_DIR", str(tmp_path))
    return Store()


@pytest.fixture
def parser():
    return build_parser()


def test_add_user_succeeds(store, parser):
    args = parser.parse_args(["add-user", "--name", "Alice", "--email", "alice@test.com"])
    assert run(args, store) == 0
    assert store.get_user_by_name("Alice") is not None


def test_add_duplicate_user_fails(store, parser):
    store.add_user("Alice")
    args = parser.parse_args(["add-user", "--name", "Alice"])
    assert run(args, store) == 1


def test_list_users(store, parser):
    store.add_user("Alice")
    store.add_user("Bob")
    args = parser.parse_args(["list-users"])
    assert run(args, store) == 0


def test_delete_user_cascades_projects_and_tasks(store, parser):
    store.add_user("Alice")
    store.add_project("Alice", "P")
    store.add_task("P", "T")
    args = parser.parse_args(["delete-user", "--name", "Alice"])
    assert run(args, store) == 0
    assert store.get_user_by_name("Alice") is None
    assert store.get_project_by_title("P") is None


def test_add_project_succeeds(store, parser):
    store.add_user("Alice")
    args = parser.parse_args(["add-project", "--user", "Alice", "--title", "My Project"])
    assert run(args, store) == 0
    assert store.get_project_by_title("My Project") is not None


def test_add_project_unknown_user_fails(store, parser):
    args = parser.parse_args(["add-project", "--user", "Ghost", "--title", "X"])
    assert run(args, store) == 1


def test_add_task_succeeds(store, parser):
    store.add_user("Alice")
    store.add_project("Alice", "P")
    args = parser.parse_args(["add-task", "--project", "P", "--title", "T1", "--assigned-to", "Alice"])
    assert run(args, store) == 0
    task = store.get_task_by_title("P", "T1")
    assert task.assigned_to == "Alice"


def test_add_task_unknown_project_fails(store, parser):
    args = parser.parse_args(["add-task", "--project", "Ghost", "--title", "T"])
    assert run(args, store) == 1


def test_complete_task_succeeds(store, parser):
    store.add_user("Alice")
    store.add_project("Alice", "P")
    store.add_task("P", "T1")
    args = parser.parse_args(["complete-task", "--project", "P", "--task", "T1"])
    assert run(args, store) == 0
    assert store.get_task_by_title("P", "T1").status == "complete"


def test_show_user(store, parser):
    store.add_user("Alice", "alice@test.com")
    store.add_project("Alice", "P")
    store.add_task("P", "T")
    args = parser.parse_args(["show-user", "--name", "Alice"])
    assert run(args, store) == 0


def test_link_task_many_to_many(store, parser):
    store.add_user("Alice")
    store.add_project("Alice", "P1")
    store.add_project("Alice", "P2")
    store.add_task("P1", "Shared Task")
    args = parser.parse_args(["link-task", "--project", "P2", "--task", "Shared Task"])
    assert run(args, store) == 0
    task = store.get_task_by_title("P2", "Shared Task")
    assert task is not None
    assert len(task.project_ids) == 2

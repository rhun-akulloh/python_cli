import pytest
from models.person import Person
from models.user import User
from models.project import Project
from models.task import Task


@pytest.fixture(autouse=True)
def reset_id_counters():
    User._id_counter = 1
    Project._id_counter = 1
    Task._id_counter = 1
    yield


def test_user_valid_creation():
    u = User("Alice", "alice@example.com")
    assert u.name == "Alice"
    assert u.email == "alice@example.com"


def test_user_empty_name_raises():
    with pytest.raises(ValueError):
        User("", "a@b.com")


def test_user_inherits_from_person():
    user = User("Alice", "alice@example.com")
    assert isinstance(user, Person)
    assert user.name == "Alice"


def test_user_invalid_email_raises():
    with pytest.raises(ValueError):
        User("Alice", "not-an-email")


def test_user_add_remove_project():
    u = User("Alice")
    u.add_project(1)
    u.add_project(1)  # duplicate should be ignored
    assert u.project_ids == [1]
    u.remove_project(1)
    assert u.project_ids == []


def test_user_round_trip():
    u = User("Diana", "diana@example.com")
    u.add_project(3)
    r = User.from_dict(u.to_dict())
    assert r.name == u.name and r.email == u.email and r.project_ids == u.project_ids


def test_project_creation():
    p = Project("My Project", "desc", "2025-12-31", "Alice")
    assert p.title == "My Project"
    assert p.due_date == "2025-12-31"


def test_project_invalid_due_date_raises():
    with pytest.raises(ValueError):
        Project("X", due_date="not-a-date")


def test_task_creation_and_mark_complete():
    t = Task("Deploy", 1, "Alice")
    assert t.project_ids == [1]
    assert t.status == "pending"
    t.mark_complete()
    assert t.status == "complete"


def test_task_invalid_status_raises():
    with pytest.raises(ValueError):
        Task("X", 1, status="unknown")


def test_task_many_to_many():
    t = Task("Shared Task", [1, 2])
    assert t.project_ids == [1, 2]
    t.add_project_id(3)
    assert 3 in t.project_ids
    t.remove_project_id(1)
    assert 1 not in t.project_ids

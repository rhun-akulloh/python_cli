# Project Management CLI

A CLI for managing users, projects, and tasks. Built with Python and `rich`.

## Setup

Requires Python 3.10+ and [pipenv](https://pipenv.pypa.io/).

```bash
pipenv install --dev
pipenv run python main.py list-users
```

## Usage

```bash
python main.py <command> [options]
```

### Users

| Command | Description |
|---|---|
| `add-user --name "Alice" --email "alice@example.com"` | Create a new user |
| `list-users` | List all users |
| `show-user --name "Alice"` | Show a user with their projects and tasks |
| `delete-user --name "Alice"` | Delete a user (cascades to projects and tasks) |

### Projects

| Command | Description |
|---|---|
| `add-project --user "Alice" --title "My App"` | Add a project for a user |
| `add-project --user "Alice" --title "My App" --description "..." --due-date "2025-12-31"` | With optional fields |
| `list-projects` | List all projects |
| `list-projects --user "Alice"` | Filter by owner |
| `delete-project --title "My App"` | Delete a project (cascades to tasks) |

### Tasks

| Command | Description |
|---|---|
| `add-task --project "My App" --title "Write tests"` | Add a task |
| `add-task --project "My App" --title "Deploy" --assigned-to "Alice"` | With assignment |
| `list-tasks --project "My App"` | List tasks in a project |
| `complete-task --project "My App" --task "Write tests"` | Mark complete |
| `delete-task --project "My App" --task "Write tests"` | Delete a task |

## Running Tests

```bash
pytest tests/ -v
```

## Project Structure

```
python_cli/
├── main.py
├── models/
│   ├── person.py
│   ├── user.py
│   ├── project.py
│   └── task.py
├── utils/
│   ├── storage.py
│   └── display.py
├── data/
└── tests/
    ├── test_models.py
    └── test_cli.py
```

Data is stored as JSON in `data/`. Delete the folder to reset everything.

**Limitations:** no `edit` command yet; no file locking for concurrent writes.


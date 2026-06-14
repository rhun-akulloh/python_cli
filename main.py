#!/usr/bin/env python3

import argparse
import sys

from utils.storage import Store
from utils import display


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pmcli",
        description="Project Management CLI — manage users, projects, and tasks",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  pmcli add-user --name 'Alice' --email 'alice@example.com'\n"
            "  pmcli add-project --user 'Alice' --title 'CLI Tool' --due-date '2025-12-31'\n"
            "  pmcli add-task --project 'CLI Tool' --title 'Implement add-task'\n"
            "  pmcli complete-task --project 'CLI Tool' --task 'Implement add-task'\n"
            "  pmcli show-user --name 'Alice'\n"
        ),
    )
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    sub.required = True

    # users
    p = sub.add_parser("add-user", help="Add a new user")
    p.add_argument("--name", required=True, help="User's full name")
    p.add_argument("--email", default="", help="User's email address")

    sub.add_parser("list-users", help="List all users")

    p = sub.add_parser("delete-user", help="Delete a user and all their projects")
    p.add_argument("--name", required=True, help="Name of the user to delete")

    p = sub.add_parser("show-user", help="Show a user with all their projects and tasks")
    p.add_argument("--name", required=True, help="User name")

    # projects
    p = sub.add_parser("add-project", help="Add a project for a user")
    p.add_argument("--user", required=True, help="Owner's name")
    p.add_argument("--title", required=True, help="Project title")
    p.add_argument("--description", default="", help="Short description")
    p.add_argument("--due-date", default="", dest="due_date", metavar="YYYY-MM-DD", help="Due date")

    p = sub.add_parser("list-projects", help="List projects (optionally filtered by user)")
    p.add_argument("--user", default="", help="Filter by owner name")

    p = sub.add_parser("delete-project", help="Delete a project and all its tasks")
    p.add_argument("--title", required=True, help="Project title")

    # tasks
    p = sub.add_parser("add-task", help="Add a task to a project")
    p.add_argument("--project", required=True, help="Project title")
    p.add_argument("--title", required=True, help="Task title")
    p.add_argument("--assigned-to", default="", dest="assigned_to", help="Assign to a user name")

    p = sub.add_parser("list-tasks", help="List all tasks for a project")
    p.add_argument("--project", required=True, help="Project title")

    p = sub.add_parser("complete-task", help="Mark a task as complete")
    p.add_argument("--project", required=True, help="Project title")
    p.add_argument("--task", required=True, help="Task title")

    p = sub.add_parser("delete-task", help="Unlink a task from a project (deletes if orphaned)")
    p.add_argument("--project", required=True, help="Project title")
    p.add_argument("--task", required=True, help="Task title")

    p = sub.add_parser("link-task", help="Link an existing task to an additional project")
    p.add_argument("--project", required=True, help="Project title to link to")
    p.add_argument("--task", required=True, help="Task title")

    return parser


def run(args: argparse.Namespace, store: Store) -> int:
    try:
        if args.command == "add-user":
            user = store.add_user(args.name, args.email)
            display.print_success(f"Added user '{user.name}'")

        elif args.command == "list-users":
            display.print_users(store.get_all_users())

        elif args.command == "delete-user":
            user = store.delete_user(args.name)
            display.print_success(f"Deleted user '{user.name}' and all their projects")

        elif args.command == "show-user":
            user = store.get_user_by_name(args.name)
            if not user:
                raise ValueError(f"User '{args.name}' not found")
            display.print_users([user])
            projects = store.get_user_projects(args.name)
            if not projects:
                display.console.print("[dim]  No projects.[/dim]")
            for project in projects:
                tasks = store.get_project_tasks(project.title)
                display.print_projects([project], title=f"Project: {project.title}")
                display.print_tasks(tasks, project.title)

        elif args.command == "add-project":
            project = store.add_project(args.user, args.title, args.description, args.due_date)
            display.print_success(f"Added project '{project.title}' for '{project.owner}'")

        elif args.command == "list-projects":
            if args.user:
                projects = store.get_user_projects(args.user)
                display.print_projects(projects, title=f"Projects — {args.user}")
            else:
                display.print_projects(store.get_all_projects())

        elif args.command == "delete-project":
            project = store.delete_project(args.title)
            display.print_success(f"Deleted project '{project.title}' and all its tasks")

        elif args.command == "add-task":
            task = store.add_task(args.project, args.title, args.assigned_to)
            display.print_success(f"Added task '{task.title}' to project '{args.project}'")

        elif args.command == "list-tasks":
            tasks = store.get_project_tasks(args.project)
            display.print_tasks(tasks, args.project)

        elif args.command == "complete-task":
            task = store.complete_task(args.project, args.task)
            display.print_success(f"Marked '{task.title}' as complete")

        elif args.command == "delete-task":
            task = store.delete_task(args.project, args.task)
            display.print_success(f"Unlinked task '{task.title}' from project '{args.project}'")

        elif args.command == "link-task":
            task = store.link_task(args.project, args.task)
            display.print_success(f"Linked task '{task.title}' to project '{args.project}'")

        return 0

    except ValueError as exc:
        display.print_error(str(exc))
        return 1


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    store = Store()
    sys.exit(run(args, store))



if __name__ == "__main__":
    main()

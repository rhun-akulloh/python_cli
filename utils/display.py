from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich import box

console = Console()

_STATUS_STYLES = {
    "pending": "bold yellow",
    "in_progress": "bold blue",
    "complete": "bold green",
}


def print_error(msg):
    console.print(f"[bold red]Error:[/bold red] {msg}")


def print_success(msg):
    console.print(f"[bold green]✓[/bold green] {msg}")


def print_users(users):
    if not users:
        console.print("[dim]No users found.[/dim]")
        return
    table = Table(title="Users", box=box.ROUNDED, show_lines=True)
    table.add_column("ID", style="dim", width=5, justify="right")
    table.add_column("Name", style="bold cyan")
    table.add_column("Email", style="cyan")
    table.add_column("Projects", justify="center")
    for user in users:
        table.add_row(str(user.id), user.name, user.email or "—", str(len(user.project_ids)))
    console.print(table)


def print_projects(projects, title="Projects"):
    if not projects:
        console.print("[dim]No projects found.[/dim]")
        return
    table = Table(title=title, box=box.ROUNDED, show_lines=True)
    table.add_column("ID", style="dim", width=5, justify="right")
    table.add_column("Title", style="bold magenta")
    table.add_column("Owner", style="cyan")
    table.add_column("Due Date")
    table.add_column("Tasks", justify="center")
    table.add_column("Description")
    for p in projects:
        table.add_row(
            str(p.id), p.title, p.owner,
            p.due_date or "—", str(len(p.task_ids)), p.description or "—",
        )
    console.print(table)


def print_tasks(tasks, project_title=""):
    if not tasks:
        console.print("[dim]No tasks found.[/dim]")
        return
    heading = f"Tasks — {project_title}" if project_title else "Tasks"
    table = Table(title=heading, box=box.ROUNDED, show_lines=True)
    table.add_column("ID", style="dim", width=5, justify="right")
    table.add_column("Title", style="bold")
    table.add_column("Assigned To", style="cyan")
    table.add_column("Status")
    for task in tasks:
        style = _STATUS_STYLES.get(task.status, "white")
        table.add_row(str(task.id), task.title, task.assigned_to or "—", Text(task.status, style=style))
    console.print(table)

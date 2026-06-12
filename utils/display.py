from rich.console import Console
from rich.table import Table
from models.user import User
from models.project import Project

console = Console()


def print_users(users: list[User]):
    table = Table(title="Users", show_lines=True)
    table.add_column("ID", style="cyan", justify="right")
    table.add_column("Name", style="bold")
    table.add_column("Email")
    table.add_column("Projects", justify="right")
    for u in users:
        table.add_row(str(u.id), u.name, u.email, str(len(u.projects)))
    console.print(table)


def print_projects(projects: list[Project], owner: str = ""):
    title = f"Projects{f' for {owner}' if owner else ''}"
    table = Table(title=title, show_lines=True)
    table.add_column("ID", style="cyan", justify="right")
    table.add_column("Title", style="bold")
    table.add_column("Description")
    table.add_column("Due Date")
    table.add_column("Tasks", justify="right")
    for p in projects:
        table.add_row(str(p.id), p.title, p.description, p.due_date, str(len(p.tasks)))
    console.print(table)


def print_tasks(project: Project):
    table = Table(title=f"Tasks for '{project.title}'", show_lines=True)
    table.add_column("ID", style="cyan", justify="right")
    table.add_column("Title", style="bold")
    table.add_column("Status")
    table.add_column("Assigned To")
    for t in project.tasks:
        status_color = {"complete": "green", "in-progress": "yellow", "pending": "red"}.get(t.status, "white")
        table.add_row(str(t.id), t.title, f"[{status_color}]{t.status}[/{status_color}]", t.assigned_to)
    console.print(table)

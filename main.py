import argparse
import sys
from rich.console import Console

from models.user import User
from models.project import Project
from models.task import Task
from utils.storage import load_users, save_users, find_user
from utils.display import print_users, print_projects, print_tasks

console = Console()


def cmd_add_user(args, users):
    if find_user(users, args.name):
        console.print(f"[red]User '{args.name}' already exists.[/red]")
        return
    try:
        user = User(args.name, args.email)
    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        return
    users.append(user)
    save_users(users)
    console.print(f"[green]✔ User '{user.name}' created (id={user.id}).[/green]")


def cmd_list_users(args, users):
    if not users:
        console.print("[yellow]No users found.[/yellow]")
        return
    print_users(users)


def cmd_add_project(args, users):
    user = find_user(users, args.user)
    if not user:
        console.print(f"[red]User '{args.user}' not found.[/red]")
        return
    if user.get_project(args.title):
        console.print(f"[red]Project '{args.title}' already exists for this user.[/red]")
        return
    project = Project(args.title, args.description or "", args.due_date or "")
    user.add_project(project)
    save_users(users)
    console.print(f"[green]✔ Project '{project.title}' added to '{user.name}' (id={project.id}).[/green]")


def cmd_list_projects(args, users):
    if args.user:
        user = find_user(users, args.user)
        if not user:
            console.print(f"[red]User '{args.user}' not found.[/red]")
            return
        print_projects(user.projects, owner=user.name)
    else:
        all_projects = [(u.name, p) for u in users for p in u.projects]
        if not all_projects:
            console.print("[yellow]No projects found.[/yellow]")
            return
        for owner, project in all_projects:
            print_projects([project], owner=owner)


def cmd_add_task(args, users):
    for user in users:
        project = user.get_project(args.project)
        if project:
            if project.get_task(args.title):
                console.print(f"[red]Task '{args.title}' already exists in this project.[/red]")
                return
            task = Task(args.title, assigned_to=args.assign or "")
            project.add_task(task)
            save_users(users)
            console.print(f"[green]✔ Task '{task.title}' added to '{project.title}' (id={task.id}).[/green]")
            return
    console.print(f"[red]Project '{args.project}' not found.[/red]")


def cmd_list_tasks(args, users):
    for user in users:
        project = user.get_project(args.project)
        if project:
            print_tasks(project)
            return
    console.print(f"[red]Project '{args.project}' not found.[/red]")


def cmd_complete_task(args, users):
    for user in users:
        project = user.get_project(args.project)
        if project:
            task = project.get_task(args.title)
            if not task:
                console.print(f"[red]Task '{args.title}' not found in '{args.project}'.[/red]")
                return
            task.complete()
            save_users(users)
            console.print(f"[green]✔ Task '{task.title}' marked as complete.[/green]")
            return
    console.print(f"[red]Project '{args.project}' not found.[/red]")


def cmd_update_task(args, users):
    for user in users:
        project = user.get_project(args.project)
        if project:
            task = project.get_task(args.title)
            if not task:
                console.print(f"[red]Task '{args.title}' not found.[/red]")
                return
            try:
                task.status = args.status
            except ValueError as e:
                console.print(f"[red]{e}[/red]")
                return
            save_users(users)
            console.print(f"[green]✔ Task '{task.title}' status updated to '{task.status}'.[/green]")
            return
    console.print(f"[red]Project '{args.project}' not found.[/red]")


def cmd_search_projects(args, users):
    keyword = args.keyword.lower()
    matches = [(u.name, p) for u in users for p in u.projects if keyword in p.title.lower() or keyword in p.description.lower()]
    if not matches:
        console.print(f"[yellow]No projects matching '{args.keyword}'.[/yellow]")
        return
    for owner, project in matches:
        print_projects([project], owner=owner)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tracker", description="CLI Project Tracker")
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")
    sub.required = True

    p = sub.add_parser("add-user", help="Create a new user")
    p.add_argument("--name", required=True)
    p.add_argument("--email", required=True)

    sub.add_parser("list-users", help="List all users")

    p = sub.add_parser("add-project", help="Add a project to a user")
    p.add_argument("--user", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--description", default="")
    p.add_argument("--due-date", dest="due_date", default="")

    p = sub.add_parser("list-projects", help="List projects (optionally for a user)")
    p.add_argument("--user", default=None)

    p = sub.add_parser("search-projects", help="Search projects by keyword")
    p.add_argument("--keyword", required=True)

    p = sub.add_parser("add-task", help="Add a task to a project")
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--assign", default="", help="Assign to a user name")

    p = sub.add_parser("list-tasks", help="List tasks for a project")
    p.add_argument("--project", required=True)

    p = sub.add_parser("complete-task", help="Mark a task as complete")
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)

    p = sub.add_parser("update-task", help="Update a task's status")
    p.add_argument("--project", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--status", required=True, choices=["pending", "in-progress", "complete"])

    return parser


COMMANDS = {
    "add-user": cmd_add_user,
    "list-users": cmd_list_users,
    "add-project": cmd_add_project,
    "list-projects": cmd_list_projects,
    "search-projects": cmd_search_projects,
    "add-task": cmd_add_task,
    "list-tasks": cmd_list_tasks,
    "complete-task": cmd_complete_task,
    "update-task": cmd_update_task,
}


if __name__ == "__main__":
    parser = build_parser()
    args = parser.parse_args()
    users = load_users()
    COMMANDS[args.command](args, users)

# Python CLI Project Tracker

This is a command-line project management tool I built using Python. It lets you manage users, projects, and tasks straight from the terminal. All data is saved to a local JSON file so nothing gets lost between sessions. I used the `rich` library to make the output look nice with colour-coded tables.

---

## What it does

- Add and list users
- Create projects and assign them to users
- Add tasks to projects, assign them to people, and track their status
- Search projects by keyword
- Mark tasks as complete or update their status
- All data is saved automatically to `data/db.json`

---

## How to set it up

You'll need Python 3.10 or higher.

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd python-CLI-Project

# 2. Set up a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## How to use it

All commands follow this format: `python main.py <command> [options]`

### Users

```bash
# Add a new user
python main.py add-user --name "John" --email "john@example.com"

# See all users
python main.py list-users
```

### Projects

```bash
# Add a project to a user
python main.py add-project --user "John" --title "CLI Tool" --description "My project" --due-date "2025-12-31"

# List projects for a specific user
python main.py list-projects --user "John"

# List all projects
python main.py list-projects

# Search projects by keyword
python main.py search-projects --keyword "CLI"
```

### Tasks

```bash
# Add a task to a project
python main.py add-task --project "CLI Tool" --title "Implement add-task" --assign "John"

# List tasks in a project
python main.py list-tasks --project "CLI Tool"

# Mark a task as complete
python main.py complete-task --project "CLI Tool" --title "Implement add-task"

# Update a task's status (pending | in-progress | complete)
python main.py update-task --project "CLI Tool" --title "Implement add-task" --status "in-progress"
```

---

## Running the tests

```bash
python -m pytest tests/ -v
# or
python -m unittest discover tests
```

There are 22 tests covering the models, storage, and CLI commands.

---

## Project structure

```
python-CLI-Project/
├── main.py               # CLI entry point (argparse)
├── requirements.txt      # External dependencies
├── data/
│   └── db.json           # Where all the data gets saved
├── models/
│   ├── base.py           # Person base class
│   ├── user.py           # User (extends Person)
│   ├── project.py        # Project (owns Tasks)
│   └── task.py           # Task
├── utils/
│   ├── storage.py        # Handles reading and writing JSON
│   └── display.py        # Prints the rich tables
└── tests/
    └── test_models.py    # All unit and integration tests
```

---

## What I learned / OOP concepts used

- Inheritance — `Person` is the base class and `User` extends it
- `@property` and setters — used to validate email format and task status
- Class attributes — ID counters on `User`, `Project`, and `Task`
- Serialisation — every class has `to_dict()` and `from_dict()` methods for JSON storage
- Error handling — `try/except` handles missing or corrupt data files gracefully

---

## Known issues

- Users and projects are looked up by name/title so renaming isn't supported yet
- No login or access control — everyone shares the same data file
- The `--due-date` flag accepts any string, there's no date format validation

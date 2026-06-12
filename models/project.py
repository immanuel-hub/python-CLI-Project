from models.task import Task


class Project:
    _id_counter = 1

    def __init__(self, title: str, description: str = "", due_date: str = "", project_id: int = None):
        self.id = project_id if project_id is not None else Project._id_counter
        Project._id_counter = max(Project._id_counter, self.id + 1)
        self._title = title
        self._description = description
        self._due_date = due_date
        self.tasks: list[Task] = []

    @property
    def title(self) -> str:
        return self._title

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str):
        self._description = value

    @property
    def due_date(self) -> str:
        return self._due_date

    @due_date.setter
    def due_date(self, value: str):
        self._due_date = value

    def add_task(self, task: Task):
        self.tasks.append(task)

    def get_task(self, title: str) -> Task | None:
        return next((t for t in self.tasks if t.title.lower() == title.lower()), None)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self._title,
            "description": self._description,
            "due_date": self._due_date,
            "tasks": [t.to_dict() for t in self.tasks],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        proj = cls(data["title"], data.get("description", ""), data.get("due_date", ""), data.get("id"))
        proj.tasks = [Task.from_dict(t) for t in data.get("tasks", [])]
        return proj

    def __str__(self) -> str:
        due = f" (due: {self._due_date})" if self._due_date else ""
        return f"[{self.id}] {self._title}{due} — {len(self.tasks)} task(s)"

    def __repr__(self) -> str:
        return f"Project(id={self.id}, title={self._title!r})"

VALID_STATUSES = ("pending", "in-progress", "complete")


class Task:
    _id_counter = 1

    def __init__(self, title: str, assigned_to: str = "", status: str = "pending", task_id: int = None):
        self.id = task_id if task_id is not None else Task._id_counter
        Task._id_counter = max(Task._id_counter, self.id + 1)
        self._title = title
        self._status = status
        self.assigned_to = assigned_to

    @property
    def title(self) -> str:
        return self._title

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        if value not in VALID_STATUSES:
            raise ValueError(f"Status must be one of {VALID_STATUSES}.")
        self._status = value

    def complete(self):
        self._status = "complete"

    def to_dict(self) -> dict:
        return {"id": self.id, "title": self._title, "status": self._status, "assigned_to": self.assigned_to}

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(data["title"], data.get("assigned_to", ""), data.get("status", "pending"), data.get("id"))

    def __str__(self) -> str:
        assignee = f" → {self.assigned_to}" if self.assigned_to else ""
        return f"[{self.id}] {self._title} ({self._status}){assignee}"

    def __repr__(self) -> str:
        return f"Task(id={self.id}, title={self._title!r}, status={self._status!r})"

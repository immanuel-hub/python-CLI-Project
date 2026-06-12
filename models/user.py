from models.base import Person
from models.project import Project


class User(Person):
    _id_counter = 1

    def __init__(self, name: str, email: str, user_id: int = None):
        super().__init__(name, email)
        self.id = user_id if user_id is not None else User._id_counter
        User._id_counter = max(User._id_counter, self.id + 1)
        self.projects: list[Project] = []

    def add_project(self, project: Project):
        self.projects.append(project)

    def get_project(self, title: str) -> Project | None:
        return next((p for p in self.projects if p.title.lower() == title.lower()), None)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self._name,
            "email": self._email,
            "projects": [p.to_dict() for p in self.projects],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        user = cls(data["name"], data["email"], data.get("id"))
        user.projects = [Project.from_dict(p) for p in data.get("projects", [])]
        return user

    def __str__(self) -> str:
        return f"[{self.id}] {self._name} <{self._email}> — {len(self.projects)} project(s)"

import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models.base import Person
from models.task import Task
from models.project import Project
from models.user import User
import utils.storage as storage


class TestPerson(unittest.TestCase):

    def test_valid_creation(self):
        p = Person("Alice", "alice@example.com")
        self.assertEqual(p.name, "Alice")
        self.assertEqual(p.email, "alice@example.com")

    def test_invalid_email(self):
        with self.assertRaises(ValueError):
            p = Person("Alice", "notanemail")
            p.email = "notanemail"
        p = Person("Alice", "alice@example.com")
        with self.assertRaises(ValueError):
            p.email = "bademail"

    def test_empty_name_setter(self):
        p = Person("Alice", "alice@example.com")
        with self.assertRaises(ValueError):
            p.name = "   "


class TestTask(unittest.TestCase):

    def setUp(self):
        Task._id_counter = 1

    def test_defaults(self):
        t = Task("Write tests")
        self.assertEqual(t.title, "Write tests")
        self.assertEqual(t.status, "pending")
        self.assertEqual(t.assigned_to, "")

    def test_complete(self):
        t = Task("Deploy")
        t.complete()
        self.assertEqual(t.status, "complete")

    def test_invalid_status(self):
        t = Task("Deploy")
        with self.assertRaises(ValueError):
            t.status = "unknown"

    def test_serialisation_roundtrip(self):
        t = Task("Write docs", "Bob", "in-progress", task_id=99)
        self.assertEqual(Task.from_dict(t.to_dict()).title, "Write docs")
        self.assertEqual(Task.from_dict(t.to_dict()).status, "in-progress")


class TestProject(unittest.TestCase):

    def setUp(self):
        Project._id_counter = 1
        Task._id_counter = 1

    def test_add_task(self):
        p = Project("API")
        p.add_task(Task("Endpoint /users"))
        self.assertEqual(len(p.tasks), 1)

    def test_get_task_case_insensitive(self):
        p = Project("API")
        p.add_task(Task("Endpoint /users"))
        self.assertIsNotNone(p.get_task("endpoint /users"))

    def test_serialisation_roundtrip(self):
        p = Project("API", "desc", "2025-12-31", project_id=5)
        p.add_task(Task("t1"))
        restored = Project.from_dict(p.to_dict())
        self.assertEqual(restored.title, "API")
        self.assertEqual(len(restored.tasks), 1)


class TestUser(unittest.TestCase):

    def setUp(self):
        User._id_counter = 1
        Project._id_counter = 1

    def test_add_project(self):
        u = User("John", "john@example.com")
        u.add_project(Project("CLI Tool"))
        self.assertEqual(len(u.projects), 1)

    def test_get_project_case_insensitive(self):
        u = User("John", "john@example.com")
        u.add_project(Project("CLI Tool"))
        self.assertIsNotNone(u.get_project("cli tool"))

    def test_serialisation_roundtrip(self):
        u = User("John", "john@example.com", user_id=3)
        u.add_project(Project("CLI Tool"))
        restored = User.from_dict(u.to_dict())
        self.assertEqual(restored.name, "John")
        self.assertEqual(len(restored.projects), 1)


class TestStorage(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self.tmp.close()
        storage.DATA_FILE = self.tmp.name
        User._id_counter = 1

    def tearDown(self):
        os.unlink(self.tmp.name)

    def test_save_and_load(self):
        users = [User("Alice", "alice@example.com")]
        storage.save_users(users)
        loaded = storage.load_users()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].name, "Alice")

    def test_load_missing_file(self):
        storage.DATA_FILE = "/tmp/nonexistent_tracker_db.json"
        self.assertEqual(storage.load_users(), [])

    def test_load_corrupt_file(self):
        with open(self.tmp.name, "w") as f:
            f.write("{corrupt json")
        self.assertEqual(storage.load_users(), [])

    def test_find_user(self):
        users = [User("Bob", "bob@example.com")]
        self.assertIsNotNone(storage.find_user(users, "bob"))
        self.assertIsNone(storage.find_user(users, "Alice"))


class TestCLIHandlers(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self.tmp.close()
        storage.DATA_FILE = self.tmp.name
        User._id_counter = 1
        Project._id_counter = 1
        Task._id_counter = 1

    def tearDown(self):
        os.unlink(self.tmp.name)

    def _run(self, cmd: str):
        from main import build_parser, COMMANDS
        parser = build_parser()
        args = parser.parse_args(cmd.split())
        users = storage.load_users()
        COMMANDS[args.command](args, users)
        return storage.load_users()

    def test_add_and_list_user(self):
        users = self._run("add-user --name Alice --email alice@example.com")
        self.assertEqual(len(users), 1)
        self.assertEqual(users[0].name, "Alice")

    def test_duplicate_user_rejected(self):
        self._run("add-user --name Alice --email alice@example.com")
        users = self._run("add-user --name Alice --email alice2@example.com")
        self.assertEqual(len(users), 1)

    def test_add_project(self):
        self._run("add-user --name Alice --email alice@example.com")
        users = self._run("add-project --user Alice --title MyApp --description ACoolApp")
        self.assertEqual(len(users[0].projects), 1)

    def test_add_task_and_complete(self):
        self._run("add-user --name Alice --email alice@example.com")
        self._run("add-project --user Alice --title MyApp")
        self._run("add-task --project MyApp --title Setup --assign Alice")
        self._run("complete-task --project MyApp --title Setup")
        users = storage.load_users()
        task = users[0].projects[0].tasks[0]
        self.assertEqual(task.status, "complete")

    def test_update_task_status(self):
        self._run("add-user --name Alice --email alice@example.com")
        self._run("add-project --user Alice --title MyApp")
        self._run("add-task --project MyApp --title Setup")
        self._run("update-task --project MyApp --title Setup --status in-progress")
        users = storage.load_users()
        self.assertEqual(users[0].projects[0].tasks[0].status, "in-progress")


if __name__ == "__main__":
    unittest.main()

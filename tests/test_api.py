import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.app import database
from backend.app.main import app


class MindScopeApiTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        self.path_patcher = patch.object(database, "DATABASE_PATH", self.db_path)
        self.path_patcher.start()
        database.initialize_database()
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()
        self.path_patcher.stop()
        self.temp_dir.cleanup()

    def test_health(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "online")

    def test_create_focus_session(self):
        response = self.client.post("/api/focus-sessions", json={
            "duration_minutes": 25, "focus_score": 8,
            "distractions": 2, "context": "Reading"
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], "saved")

    def test_focus_score_validation(self):
        response = self.client.post("/api/focus-sessions", json={
            "duration_minutes": 25, "focus_score": 11, "distractions": 0
        })
        self.assertEqual(response.status_code, 422)

    def test_memory_attempt(self):
        response = self.client.post("/api/memory-attempts", json={
            "language": "en", "total_words": 8, "recalled_words": 6
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["accuracy"], 75.0)

    def test_memory_recall_cannot_exceed_total(self):
        response = self.client.post("/api/memory-attempts", json={
            "total_words": 5, "recalled_words": 6
        })
        self.assertEqual(response.status_code, 400)

    def test_summary(self):
        response = self.client.get("/api/summary")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["focus_sessions"], 0)


if __name__ == "__main__":
    unittest.main()

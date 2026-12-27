import unittest
from fastapi.testclient import TestClient
from backend.main import app
from backend.logger import clear_logs
from backend.state_manager import reset_state


class SimulationTest(unittest.TestCase):
    def setUp(self):
        clear_logs()
        reset_state()
        self.client = TestClient(app)

    def test_dashboard(self):
        page = self.client.get("/dashboard")
        self.assertEqual(page.status_code, 200)
        self.assertIn("location.origin", page.text)
        self.assertNotIn("onrender.com", page.text)

    def test_simulation(self):
        self.assertEqual(self.client.post("/robot/task", json={"task_type":" "}).status_code,422)
        self.assertEqual(self.client.post("/robot/task", json={"task_type":"SCAN"}).status_code,200)
        result = self.client.post("/simulate/step").json()
        self.assertEqual(result["state"], self.client.get("/robot/state").json())
        self.assertEqual(result["decision"], self.client.get("/logs/decisions").json()[-1])
        self.assertTrue(self.client.get("/logs/events").json())

    def test_recent_logs(self):
        self.client.post("/simulate/step")
        self.client.post("/simulate/step")
        for path in ("/logs/decisions", "/logs/events"):
            self.assertEqual(self.client.get(path+"?limit=0").status_code, 422)
            self.assertEqual(self.client.get(path+"?limit=1").json(), self.client.get(path).json()[-1:])

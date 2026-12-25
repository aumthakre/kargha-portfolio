import tempfile
import unittest
from pathlib import Path
from app import app

class StudioTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, DATABASE=str(Path(tempfile.mkdtemp(prefix="kargha-test-")) / "test.sqlite3"))
        self.client = app.test_client()
        self.client.get("/")
        with self.client.session_transaction() as s:
            self.token = s["csrf"]
        self.valid = {"csrf": self.token, "name": "Demo Buyer", "email": "buyer@example.com", "company": "Demo", "interest": "Sampling", "message": "Looking for a small fabric sample."}

    def test_pages_and_empty_inbox(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertIn(b"No enquiries yet", self.client.get("/studio/inquiries").data)

    def test_submit_and_review(self):
        response = self.client.post("/enquire", data=self.valid, follow_redirects=True)
        self.assertIn(b"saved in this local demo", response.data)
        inbox = self.client.get("/studio/inquiries")
        self.assertIn(b"Demo Buyer", inbox.data)
        self.assertIn(b"NEW", inbox.data)
        response = self.client.post("/studio/inquiries/1/review", data={"csrf": self.token}, follow_redirects=True)
        self.assertIn(b"REVIEWED", response.data)
        self.assertEqual(self.client.post("/studio/inquiries/999/review", data={"csrf": self.token}).status_code, 404)

    def test_validation_and_csrf(self):
        invalid = dict(self.valid, email="not-an-email", message="short")
        response = self.client.post("/enquire", data=invalid, follow_redirects=True)
        self.assertIn(b"valid email", response.data)
        self.assertIn(b"10", response.data)
        self.assertIn(b"No enquiries yet", self.client.get("/studio/inquiries").data)
        self.assertEqual(self.client.post("/enquire", data=dict(self.valid, csrf="wrong")).status_code, 400)

    def test_escaping(self):
        payload = dict(self.valid, message="<script>alert(1)</script> sample request")
        self.client.post("/enquire", data=payload)
        response = self.client.get("/studio/inquiries")
        self.assertIn(b"&lt;script&gt;", response.data)
        self.assertNotIn(b"<script>alert", response.data)

if __name__ == "__main__":
    unittest.main()

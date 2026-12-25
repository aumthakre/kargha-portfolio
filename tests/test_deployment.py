import unittest
from unittest.mock import patch
import app as site

class HostedPreviewTests(unittest.TestCase):
    def test_preview_never_opens_inbox_or_database(self):
        with patch.object(site, "HOSTED", True), patch.object(site, "init_db") as init:
            client = site.app.test_client()
            response = client.get("/")
            self.assertEqual(response.status_code, 200)
            self.assertIn(b"Enquiries are unavailable online", response.data)
            self.assertNotIn(b'Demo inbox', response.data)
            self.assertNotIn(b'<form', response.data)
            self.assertEqual(client.post("/enquire").status_code, 404)
            self.assertEqual(client.get("/studio/inquiries").status_code, 404)
            self.assertEqual(client.post("/studio/inquiries/1/review").status_code, 404)
            css = client.get("/static/style.css")
            self.assertEqual(css.status_code, 200)
            css.close()
            init.assert_not_called()

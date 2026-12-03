"""End-to-end tests for the ScholarDesk Student CRUD portal."""

import re
import tempfile
import unittest
from pathlib import Path

from student_portal import create_app


class StudentPortalTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_scholardesk.db"
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret",
                "DATABASE": str(self.db_path),
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def _extract_csrf(self, html_bytes):
        html = html_bytes.decode("utf-8")
        match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
        self.assertIsNotNone(match, "CSRF hidden input not found in form HTML")
        return match.group(1)

    def test_dashboard_renders_seeded_owner_record(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        body = res.get_data(as_text=True)
        self.assertIn("Abdul Basit", body)
        self.assertIn("24-ST-022", body)

    def _extract_tbody(self, html):
        match = re.search(r"<tbody>(.*?)</tbody>", html, flags=re.DOTALL)
        self.assertIsNotNone(match, "Directory table body not found")
        return match.group(1)

    def test_search_and_status_filter(self):
        res = self.client.get("/?q=24-ST-022")
        self.assertEqual(res.status_code, 200)
        tbody = self._extract_tbody(res.get_data(as_text=True))
        self.assertIn("Abdul Basit", tbody)
        self.assertNotIn("Ayesha Khan", tbody)

        res_leave = self.client.get("/?status=On+Leave")
        self.assertEqual(res_leave.status_code, 200)
        leave_tbody = self._extract_tbody(res_leave.get_data(as_text=True))
        self.assertIn("Ayesha Khan", leave_tbody)
        self.assertNotIn("Abdul Basit", leave_tbody)

    def test_create_view_edit_and_delete_student(self):
        # 1. Load add form and extract CSRF token
        form_page = self.client.get("/students/add")
        self.assertEqual(form_page.status_code, 200)
        token = self._extract_csrf(form_page.data)

        # 2. Create a new student
        create_res = self.client.post(
            "/students/add",
            data={
                "csrf_token": token,
                "roll_number": "24-st-099",
                "full_name": "Bilal Tariq",
                "department": "Cyber Security",
                "semester": "4th Semester",
                "email": "bilal.tariq@university.edu",
                "status": "Active",
                "notes": "Network security lab.",
            },
            follow_redirects=True,
        )
        self.assertEqual(create_res.status_code, 200)
        create_body = create_res.get_data(as_text=True)
        self.assertIn("24-ST-099", create_body)
        self.assertIn("Bilal Tariq", create_body)
        self.assertIn("Enrolled Bilal Tariq (24-ST-099).", create_body)

        # Find created student ID from the Edit link in profile page
        match = re.search(r"/students/(\d+)/edit", create_body)
        self.assertIsNotNone(match)
        student_id = match.group(1)

        # 3. Edit student
        edit_page = self.client.get(f"/students/{student_id}/edit")
        edit_token = self._extract_csrf(edit_page.data)
        edit_res = self.client.post(
            f"/students/{student_id}/edit",
            data={
                "csrf_token": edit_token,
                "roll_number": "24-ST-099",
                "full_name": "Bilal Tariq Updated",
                "department": "Cyber Security",
                "semester": "5th Semester",
                "email": "bilal@university.edu",
                "status": "Graduated",
                "notes": "Completed project.",
            },
            follow_redirects=True,
        )
        self.assertEqual(edit_res.status_code, 200)
        edit_body = edit_res.get_data(as_text=True)
        self.assertIn("Bilal Tariq Updated", edit_body)
        self.assertIn("Graduated", edit_body)

        # 4. Delete student
        delete_page = self.client.get(f"/students/{student_id}/remove")
        self.assertEqual(delete_page.status_code, 200)
        del_token = self._extract_csrf(delete_page.data)
        del_res = self.client.post(
            f"/students/{student_id}/remove",
            data={"csrf_token": del_token},
            follow_redirects=True,
        )
        self.assertEqual(del_res.status_code, 200)
        self.assertIn("Removed Bilal Tariq Updated (24-ST-099)", del_res.get_data(as_text=True))
        refreshed = self.client.get("/")
        self.assertNotIn("24-ST-099", refreshed.get_data(as_text=True))

        # 5. Verify deleted record returns 404
        missing_res = self.client.get(f"/students/{student_id}")
        self.assertEqual(missing_res.status_code, 404)

    def test_validation_and_duplicate_roll_number(self):
        form_page = self.client.get("/students/add")
        token = self._extract_csrf(form_page.data)

        bad_res = self.client.post(
            "/students/add",
            data={
                "csrf_token": token,
                "roll_number": "24-ST-022",
                "full_name": "A",
                "department": "",
                "semester": "4th Semester",
                "email": "not-an-email",
                "status": "Active",
                "notes": "",
            },
        )
        self.assertEqual(bad_res.status_code, 200)
        body = bad_res.get_data(as_text=True)
        self.assertIn("already assigned", body)
        self.assertIn("Full name must be at least 2 characters", body)
        self.assertIn("Department is required", body)
        self.assertIn("Enter a valid email address", body)

    def test_csrf_protection_blocks_missing_token(self):
        res = self.client.post(
            "/students/add",
            data={"roll_number": "24-ST-500", "full_name": "No Token"},
        )
        self.assertEqual(res.status_code, 400)


if __name__ == "__main__":
    unittest.main()

from tests.conftest import register_user, login_user, auth_header


def create_admin_token(client):
    register_user(client, name="Admin", email="admin@example.com", role="admin")
    return login_user(client, email="admin@example.com")


def create_student_token(client):
    register_user(client)
    return login_user(client)


class TestListCourses:
    def test_list_courses_public(self, client):
        """Anyone can list active courses without authentication."""
        response = client.get("/courses/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_list_courses_shows_only_active(self, client):
        token = create_admin_token(client)
        # Create active and inactive courses
        client.post("/courses/", json={"title": "Active", "code": "ACT1", "capacity": 30},
                     headers=auth_header(token))
        client.post("/courses/", json={"title": "Inactive", "code": "INACT1", "capacity": 30},
                     headers=auth_header(token))
        # Deactivate one
        courses = client.get("/courses/").json()
        inactive_id = [c for c in courses if c["code"] == "INACT1"][0]["id"]
        client.patch(f"/courses/{inactive_id}", json={"is_active": False},
                     headers=auth_header(token))

        response = client.get("/courses/")
        codes = [c["code"] for c in response.json()]
        assert "ACT1" in codes
        assert "INACT1" not in codes


class TestGetCourse:
    def test_get_course_by_id(self, client):
        token = create_admin_token(client)
        create_resp = client.post("/courses/", json={"title": "Math", "code": "MATH1", "capacity": 30},
                                   headers=auth_header(token))
        course_id = create_resp.json()["id"]

        response = client.get(f"/courses/{course_id}")
        assert response.status_code == 200
        assert response.json()["code"] == "MATH1"

    def test_get_nonexistent_course(self, client):
        response = client.get("/courses/9999")
        assert response.status_code == 404


class TestCreateCourse:
    def test_admin_creates_course(self, client):
        token = create_admin_token(client)
        response = client.post("/courses/", json={
            "title": "Python 101", "code": "PY101", "capacity": 50
        }, headers=auth_header(token))
        assert response.status_code == 201
        assert response.json()["code"] == "PY101"

    def test_student_cannot_create_course(self, client):
        token = create_student_token(client)
        response = client.post("/courses/", json={
            "title": "Hacking", "code": "HACK1", "capacity": 10
        }, headers=auth_header(token))
        assert response.status_code == 403

    def test_duplicate_course_code(self, client):
        token = create_admin_token(client)
        client.post("/courses/", json={"title": "Title A", "code": "DUP1", "capacity": 10},
                     headers=auth_header(token))
        response = client.post("/courses/", json={"title": "Title B", "code": "DUP1", "capacity": 10},
                                headers=auth_header(token))
        assert response.status_code == 400

    def test_zero_capacity_rejected(self, client):
        token = create_admin_token(client)
        response = client.post("/courses/", json={
            "title": "Empty", "code": "ZERO1", "capacity": 0
        }, headers=auth_header(token))
        assert response.status_code == 422


class TestUpdateCourse:
    def test_admin_updates_course(self, client):
        token = create_admin_token(client)
        create_resp = client.post("/courses/", json={"title": "Old", "code": "UPD1", "capacity": 20},
                                   headers=auth_header(token))
        course_id = create_resp.json()["id"]

        response = client.patch(f"/courses/{course_id}", json={"title": "New Title"},
                                 headers=auth_header(token))
        assert response.status_code == 200
        assert response.json()["title"] == "New Title"

    def test_student_cannot_update_course(self, client):
        admin_token = create_admin_token(client)
        create_resp = client.post("/courses/", json={"title": "Locked", "code": "LCK1", "capacity": 20},
                                   headers=auth_header(admin_token))
        course_id = create_resp.json()["id"]

        student_token = create_student_token(client)
        response = client.patch(f"/courses/{course_id}", json={"title": "Hacked"},
                                 headers=auth_header(student_token))
        assert response.status_code == 403

    def test_deactivate_course(self, client):
        token = create_admin_token(client)
        create_resp = client.post("/courses/", json={"title": "ToDisable", "code": "DIS1", "capacity": 20},
                                   headers=auth_header(token))
        course_id = create_resp.json()["id"]

        response = client.patch(f"/courses/{course_id}", json={"is_active": False},
                                 headers=auth_header(token))
        assert response.status_code == 200
        assert response.json()["is_active"] is False

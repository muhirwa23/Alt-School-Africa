from tests.conftest import register_user, login_user, auth_header


def setup_admin_and_course(client):
    """Helper: create admin, login, create a course, return (admin_token, course_id)."""
    register_user(client, name="Admin", email="admin@example.com", role="admin")
    admin_token = login_user(client, email="admin@example.com")
    resp = client.post("/courses/", json={"title": "FastAPI", "code": "FA101", "capacity": 2},
                        headers=auth_header(admin_token))
    return admin_token, resp.json()["id"]


def setup_student(client, email="student@example.com"):
    """Helper: register student and return token."""
    register_user(client, name="Student", email=email)
    return login_user(client, email=email)


class TestEnrollment:
    def test_student_enrolls(self, client):
        admin_token, course_id = setup_admin_and_course(client)
        student_token = setup_student(client)

        response = client.post("/enrollments/", json={"course_id": course_id},
                                headers=auth_header(student_token))
        assert response.status_code == 201

    def test_duplicate_enrollment(self, client):
        admin_token, course_id = setup_admin_and_course(client)
        student_token = setup_student(client)

        client.post("/enrollments/", json={"course_id": course_id},
                     headers=auth_header(student_token))
        response = client.post("/enrollments/", json={"course_id": course_id},
                                headers=auth_header(student_token))
        assert response.status_code == 400
        assert "Already enrolled" in response.json()["detail"]

    def test_enroll_full_course(self, client):
        admin_token, course_id = setup_admin_and_course(client)  # capacity = 2

        # Fill both seats
        s1 = setup_student(client, email="s1@example.com")
        s2 = setup_student(client, email="s2@example.com")
        client.post("/enrollments/", json={"course_id": course_id}, headers=auth_header(s1))
        client.post("/enrollments/", json={"course_id": course_id}, headers=auth_header(s2))

        # Third student should fail
        s3 = setup_student(client, email="s3@example.com")
        response = client.post("/enrollments/", json={"course_id": course_id},
                                headers=auth_header(s3))
        assert response.status_code == 400
        assert "full" in response.json()["detail"].lower()

    def test_enroll_inactive_course(self, client):
        admin_token, course_id = setup_admin_and_course(client)
        client.patch(f"/courses/{course_id}", json={"is_active": False},
                      headers=auth_header(admin_token))

        student_token = setup_student(client)
        response = client.post("/enrollments/", json={"course_id": course_id},
                                headers=auth_header(student_token))
        assert response.status_code == 400
        assert "not active" in response.json()["detail"].lower()

    def test_admin_cannot_enroll(self, client):
        admin_token, course_id = setup_admin_and_course(client)
        response = client.post("/enrollments/", json={"course_id": course_id},
                                headers=auth_header(admin_token))
        assert response.status_code == 403

    def test_enroll_nonexistent_course(self, client):
        student_token = setup_student(client)
        response = client.post("/enrollments/", json={"course_id": 9999},
                                headers=auth_header(student_token))
        assert response.status_code == 400


class TestDeregister:
    def test_student_deregisters(self, client):
        admin_token, course_id = setup_admin_and_course(client)
        student_token = setup_student(client)

        client.post("/enrollments/", json={"course_id": course_id},
                     headers=auth_header(student_token))
        response = client.delete(f"/enrollments/{course_id}",
                                  headers=auth_header(student_token))
        assert response.status_code == 204

    def test_deregister_not_enrolled(self, client):
        admin_token, course_id = setup_admin_and_course(client)
        student_token = setup_student(client)

        response = client.delete(f"/enrollments/{course_id}",
                                  headers=auth_header(student_token))
        assert response.status_code == 400


class TestAdminEnrollments:
    def test_admin_views_all_enrollments(self, client):
        admin_token, course_id = setup_admin_and_course(client)
        student_token = setup_student(client)
        client.post("/enrollments/", json={"course_id": course_id},
                     headers=auth_header(student_token))

        response = client.get("/enrollments/admin/all", headers=auth_header(admin_token))
        assert response.status_code == 200
        assert len(response.json()) == 1

    def test_admin_views_course_enrollments(self, client):
        admin_token, course_id = setup_admin_and_course(client)
        student_token = setup_student(client)
        client.post("/enrollments/", json={"course_id": course_id},
                     headers=auth_header(student_token))

        response = client.get(f"/enrollments/admin/course/{course_id}",
                               headers=auth_header(admin_token))
        assert response.status_code == 200
        assert len(response.json()) == 1

    def test_admin_removes_student(self, client):
        admin_token, course_id = setup_admin_and_course(client)
        student_token = setup_student(client)
        enroll_resp = client.post("/enrollments/", json={"course_id": course_id},
                                   headers=auth_header(student_token))
        enrollment_id = enroll_resp.json()["id"]

        response = client.delete(f"/enrollments/admin/{enrollment_id}",
                                  headers=auth_header(admin_token))
        assert response.status_code == 204

    def test_student_cannot_view_all_enrollments(self, client):
        student_token = setup_student(client)
        response = client.get("/enrollments/admin/all", headers=auth_header(student_token))
        assert response.status_code == 403

    def test_no_auth_cannot_view_enrollments(self, client):
        response = client.get("/enrollments/admin/all")
        assert response.status_code == 401

from tests.conftest import register_user, login_user, auth_header


class TestRegister:
    def test_register_student(self, client):
        response = register_user(client)
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["role"] == "student"
        assert "hashed_password" not in data

    def test_register_admin(self, client):
        response = register_user(client, name="Admin", email="admin@example.com", role="admin")
        assert response.status_code == 201
        assert response.json()["role"] == "admin"

    def test_register_duplicate_email(self, client):
        register_user(client)
        response = register_user(client)
        assert response.status_code == 400

    def test_register_invalid_email(self, client):
        response = client.post("/auth/register", json={
            "name": "Test",
            "email": "not-an-email",
            "password": "password123"
        })
        assert response.status_code == 422

    def test_register_short_password(self, client):
        response = client.post("/auth/register", json={
            "name": "Test",
            "email": "test@example.com",
            "password": "short"
        })
        assert response.status_code == 422


class TestLogin:
    def test_login_success(self, client):
        register_user(client)
        response = client.post("/auth/login", data={
            "username": "test@example.com",
            "password": "password123"
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client):
        register_user(client)
        response = client.post("/auth/login", data={
            "username": "test@example.com",
            "password": "wrongpassword"
        })
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client):
        response = client.post("/auth/login", data={
            "username": "nobody@example.com",
            "password": "password123"
        })
        assert response.status_code == 401

    def test_login_inactive_user(self, client, db_session):
        register_user(client)
        from app.models.user import User
        user = db_session.query(User).first()
        user.is_active = False
        db_session.commit()

        response = client.post("/auth/login", data={
            "username": "test@example.com",
            "password": "password123"
        })
        assert response.status_code == 401


class TestProfile:
    def test_get_profile(self, client):
        register_user(client)
        token = login_user(client)
        response = client.get("/users/me", headers=auth_header(token))
        assert response.status_code == 200
        assert response.json()["email"] == "test@example.com"

    def test_get_profile_no_token(self, client):
        response = client.get("/users/me")
        assert response.status_code == 401

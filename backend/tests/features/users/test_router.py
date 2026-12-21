
from uuid import uuid4

import pytest
from httpx import AsyncClient


class TestCreateUser:
    async def test_create_user(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/users/",
            json={
                "email": "create@example.com",
                "hashed_password": "a" * 20,
                "full_name": "John Doe",
            },
        )

        assert response.status_code == 201

        data = response.json()

        assert data["email"] == "create@example.com"
        assert data["full_name"] == "John Doe"
        assert "public_id" in data
        assert "hashed_password" not in data

    async def test_create_user_invalid_email(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/users/",
            json={
                "email": "invalid-email",
                "hashed_password": "a" * 20,
            },
        )

        assert response.status_code == 422

    async def test_create_user_short_password(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/users/",
            json={
                "email": "short@example.com",
                "hashed_password": "short",
            },
        )

        assert response.status_code == 422

    async def test_create_user_extra_field(self, client: AsyncClient):
        response = await client.post(
            "/api/v1/users/",
            json={
                "email": "extra@example.com",
                "hashed_password": "a" * 20,
                "is_admin": True,
            },
        )

        assert response.status_code == 422

    async def test_create_user_duplicate_email(self, client: AsyncClient):
        payload = {
            "email": "duplicate@example.com",
            "hashed_password": "a" * 20,
        }

        first_response = await client.post("/api/v1/users/", json=payload)
        second_response = await client.post("/api/v1/users/", json=payload)

        assert first_response.status_code == 201
        assert second_response.status_code == 409


class TestGetUsers:
    async def test_get_users(self, client: AsyncClient):
        response = await client.get("/api/v1/users/")

        assert response.status_code == 200

        data = response.json()

        assert "users" in data
        assert "total" in data
        assert isinstance(data["users"], list)
        assert isinstance(data["total"], int)

    async def test_get_users_with_pagination(self, client: AsyncClient):
        response = await client.get(
            "/api/v1/users/",
            params={"skip": 0, "limit": 10},
        )

        assert response.status_code == 200

        data = response.json()

        assert len(data["users"]) <= 10

    async def test_get_users_invalid_pagination(self, client: AsyncClient):
        response = await client.get(
            "/api/v1/users/",
            params={"skip": -1},
        )

        assert response.status_code == 422

    async def test_get_users_with_email_filter(self, client: AsyncClient):
        await client.post(
            "/api/v1/users/",
            json={
                "email": "filter@example.com",
                "hashed_password": "a" * 20,
            },
        )

        response = await client.get(
            "/api/v1/users/",
            params={"email": "FILTER@example.com"},
        )

        assert response.status_code == 200

        data = response.json()

        assert data["total"] == 1
        assert data["users"][0]["email"] == "filter@example.com"

    async def test_get_users_with_full_name_filter(self, client: AsyncClient):
        await client.post(
            "/api/v1/users/",
            json={
                "email": "fullname@example.com",
                "hashed_password": "a" * 20,
                "full_name": "John Doe",
            },
        )

        response = await client.get(
            "/api/v1/users/",
            params={"full_name": "John"},
        )

        assert response.status_code == 200

        data = response.json()

        assert data["total"] == 1
        assert data["users"][0]["full_name"] == "John Doe"

    async def test_get_users_invalid_email_filter(self, client: AsyncClient):
        response = await client.get(
            "/api/v1/users/",
            params={"email": "invalid-email"},
        )

        assert response.status_code == 422


class TestGetUser:
    async def test_get_user(self, client: AsyncClient):
        create_response = await client.post(
            "/api/v1/users/",
            json={
                "email": "get@example.com",
                "hashed_password": "a" * 20,
                "full_name": "John Doe",
            },
        )

        public_id = create_response.json()["public_id"]

        response = await client.get(f"/api/v1/users/{public_id}")

        assert response.status_code == 200

        data = response.json()

        assert data["public_id"] == public_id
        assert data["email"] == "get@example.com"
        assert data["full_name"] == "John Doe"
        assert "hashed_password" not in data

    async def test_get_user_not_found(self, client: AsyncClient):
        response = await client.get(f"/api/v1/users/{uuid4()}")

        assert response.status_code == 404

    async def test_get_user_invalid_uuid(self, client: AsyncClient):
        response = await client.get("/api/v1/users/invalid-uuid")

        assert response.status_code == 422


class TestUpdateUser:
    async def test_update_user(self, client: AsyncClient):
        create_response = await client.post(
            "/api/v1/users/",
            json={
                "email": "update@example.com",
                "hashed_password": "a" * 20,
                "full_name": "John Doe",
            },
        )

        public_id = create_response.json()["public_id"]

        response = await client.patch(
            f"/api/v1/users/{public_id}",
            json={"full_name": "Jane Doe"},
        )

        assert response.status_code == 200

        data = response.json()

        assert data["public_id"] == public_id
        assert data["full_name"] == "Jane Doe"

    async def test_update_user_not_found(self, client: AsyncClient):
        response = await client.patch(
            f"/api/v1/users/{uuid4()}",
            json={"full_name": "Jane Doe"},
        )

        assert response.status_code == 404

    async def test_update_user_empty_payload(self, client: AsyncClient):
        create_response = await client.post(
            "/api/v1/users/",
            json={
                "email": "empty-update@example.com",
                "hashed_password": "a" * 20,
            },
        )

        public_id = create_response.json()["public_id"]

        response = await client.patch(
            f"/api/v1/users/{public_id}",
            json={},
        )

        assert response.status_code == 422

    async def test_update_user_invalid_name(self, client: AsyncClient):
        create_response = await client.post(
            "/api/v1/users/",
            json={
                "email": "invalid-name@example.com",
                "hashed_password": "a" * 20,
            },
        )

        public_id = create_response.json()["public_id"]

        response = await client.patch(
            f"/api/v1/users/{public_id}",
            json={"full_name": "John\nDoe"},
        )

        assert response.status_code == 422

    async def test_update_user_extra_field(self, client: AsyncClient):
        create_response = await client.post(
            "/api/v1/users/",
            json={
                "email": "extra-update@example.com",
                "hashed_password": "a" * 20,
            },
        )

        public_id = create_response.json()["public_id"]

        response = await client.patch(
            f"/api/v1/users/{public_id}",
            json={
                "full_name": "Jane Doe",
                "role": "admin",
            },
        )

        assert response.status_code == 422

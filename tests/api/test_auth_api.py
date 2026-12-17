import pytest

from api_client.models import TokenResponse, User
from utils.data_builders import UserBuilder

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_register_user(api, track_user):
    data = UserBuilder().build()
    track_user(data.email)

    response = api.register_user(data.to_api_payload())

    assert response.status_code == 201
    created = User.model_validate(response.json())
    assert created.email == data.email
    assert "password" not in response.json()


def test_duplicate_email_is_rejected(api, user):
    duplicate = UserBuilder().with_(email=user.email).build()

    response = api.register_user(duplicate.to_api_payload())

    assert response.status_code == 409
    assert "already exists" in response.json()["email"][0]


@pytest.mark.parametrize("missing", ["first_name", "last_name", "email", "password"])
def test_register_requires_field(api, missing):
    payload = UserBuilder().build().to_api_payload()
    payload.pop(missing)

    response = api.register_user(payload)

    assert response.status_code == 422
    assert missing in response.json()


def test_register_rejects_weak_password(api):
    payload = UserBuilder().with_(password="123").build().to_api_payload()

    response = api.register_user(payload)

    assert response.status_code == 422
    assert "password" in response.json()


@pytest.mark.smoke
def test_login_returns_token(api, user):
    response = api.login(user.email, user.password)

    assert response.status_code == 200
    token = TokenResponse.model_validate(response.json())
    assert token.access_token
    assert token.expires_in > 0


@pytest.mark.parametrize("email_ok, password_ok", [(True, False), (False, True), (False, False)])
def test_login_with_bad_credentials_is_unauthorized(api, user, email_ok, password_ok):
    email = user.email if email_ok else "nobody@example.com"
    password = user.password if password_ok else "Wrong!Pass#1"

    response = api.login(email, password)

    assert response.status_code == 401


def test_me_returns_current_user(api, user, token):
    response = api.me(token)

    assert response.status_code == 200
    assert response.json()["email"] == user.email


def test_me_requires_authentication(api):
    assert api.me(None).status_code == 401
    assert api.me("not-a-real-token").status_code == 401

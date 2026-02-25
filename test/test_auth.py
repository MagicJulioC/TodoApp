import asyncio

from fastapi import HTTPException
from utils import *
from routers.auth import get_db, authenticate_user, create_access_token, get_current_user,SECRET_KEY, ALGORITHM
from jose import jwt
from datetime import timedelta
import pytest

app.dependency_overrides[get_db] = override_get_db

def test_authenticate_user(test_user):
    user, token = test_user
    db = TestingSessionLocal()
    authenticated_user = authenticate_user(user.username, 'testpassword', db)
    assert authenticated_user is not None
    assert authenticated_user.username  == user.username

    non_existent_user = authenticate_user('WrongUsername', 'testpassword', db)
    assert non_existent_user is False

    wrong_password_user = authenticate_user(user.username, 'WrongPassword',db)
    assert wrong_password_user is False

def test_create_access_token(test_user):
    user, token = test_user
    expires_in = timedelta(minutes=10)
    created_token = create_access_token(user.username, user.id,user.role, expires_in)
    decoded_token = jwt.decode(created_token,SECRET_KEY,algorithms=[ALGORITHM],
                               options={'verify_signature': False})

    assert decoded_token['sub'] == user.username
    assert decoded_token['id'] == user.id
    assert decoded_token['role'] == user.role

@pytest.mark.asyncio
async def test_get_current_user(test_user):
    user,token = test_user
    #current_user = asyncio.run(get_current_user(token))   de esta manera sin el decorador
    current_user = await get_current_user(token)
    assert current_user is not None
    assert {'username': user.username, 'id': user.id, 'role': user.role}

@pytest.mark.asyncio
async def test_get_current_user_missing_payload():
    encode= {'role':'user'}
    token = jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)

    with pytest.raises(HTTPException) as excinfo:
        await get_current_user(token=token)

    assert excinfo.value.status_code == 401
    assert excinfo.value.detail == 'Could not validate user.'

def test_auth_create_user(test_created_user):

    response = client.post('/auth', json={
        'username':'codingWithJulioTest',
        'email':'julio@email.com',
        'first_name':'Julio',
        'last_name':'Test' ,
        'password':"testpassword",
        'role':'admin',
        'phone_number':'1234567890'
    })
    assert response.status_code == 201

def test_login_for_access_token(test_user):
    user,token = test_user
    response = client.post("/auth/token", data={'username':user.username,
                                               'password': 'testpassword'})
    assert response.status_code == 200
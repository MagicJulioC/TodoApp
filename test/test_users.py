from utils import *
from routers.users import get_db
from routers.auth import get_current_user
from fastapi import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user

def test_return_user(test_user):
    for route in app.routes:
        print(route.path)
    response = client.get("/user/")
    assert response.status_code == status.HTTP_200_OK
    assert response.json()['username'] == 'codingWithJulio'
    assert response.json()['email'] == 'julio@email.com'
    assert response.json()['first_name'] == 'Julio'
    assert response.json()['last_name'] == 'Test'
    assert response.json()['role'] == 'admin'
    assert response.json()['phone_number'] == '1234567890'

def test_change_number(test_user):
    change_phone = {'phone_num':'786-234-5689'}
    response = client.put('/user/change_phone',json=change_phone)
    assert response.status_code == status.HTTP_200_OK

def test_new_pass_sucess(test_user):
    for route in app.routes:
        print(route.path)
    user_verification={'password':'testpassword','new_pass':'testChangePassword'}
    response = client.put("/user/new_pass", json=user_verification)
    assert response.status_code == status.HTTP_204_NO_CONTENT

def test_new_pass_unsucess(test_user):
    for route in app.routes:
        print(route.path)
    user_verification={'password':'testFailPassword','new_pass':'testChangePassword'}
    response = client.put("/user/new_pass", json=user_verification)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {'detail':'Error on the password change'}
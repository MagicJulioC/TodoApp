from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, StaticPool, text
from sqlalchemy.orm import sessionmaker
from models import Todos
from database import Base
from main import app
from routers.auth import bcrypt_context, create_access_token

SQLALCHEMY_DATABASE_URI = "sqlite:///./testdb.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URI,
    connect_args={"check_same_thread":False},
    poolclass = StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

def override_get_current_user():
    return {'username':'codingWithJulio', 'id':1, 'role':'admin'}


client = TestClient(app)

@pytest.fixture
def test_todo():
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM todos;"))
        connection.commit()
    todo= Todos(
        title='Learn to code!',
        description='Need to learn everyday!',
        priority = 5,
        complete = False,
        owner_id = 1
    )
    db = TestingSessionLocal()
    db.add(todo)
    db.commit()
    yield todo
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM todos;"))
        connection.commit()

from models import Users  # asegúrate de importar Users

@pytest.fixture
def test_user():
    user = Users(
        username='codingWithJulio',
        email='julio@email.com',
        first_name='Julio',
        last_name='Test' ,
        hashed_password=bcrypt_context.hash("testpassword"),
        role='admin',
        phone_number='1234567890'
    )
    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    expires_in: timedelta = timedelta(minutes=10)
    token = create_access_token(user.username, user.id, user.role,expires_in)
    yield user, token
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM users;"))
        connection.commit()

@pytest.fixture
def test_created_user():
    yield
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM users;"))
        connection.commit()
from typing import Annotated
from passlib.context import CryptContext
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Path
from models import Users
from database import SessionLocal
from starlette import status
from .auth import get_current_user
router = APIRouter(
    prefix ='/user',
    tags = ['user']
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

#db_dependency =  Annotated[Session,Depends(get_db)]
user_dependency = Annotated [dict, Depends(get_current_user)]
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

class UserVerification(BaseModel):
    password: str
    new_pass: str = Field(min_length=6, max_length=100)

class changePhone(BaseModel):
    phone_num: str

@router.get("/", status_code=status.HTTP_200_OK)
async def get_user(user:user_dependency, db:Annotated[Session, Depends(get_db)]):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    user_model = db.query(Users).filter(Users.id == user.get('id')).first()
    if user_model is None:
        raise HTTPException(status_code=404, detail="Not Found")
    return user_model

@router.put("/change_phone", status_code=status.HTTP_200_OK)
async def change_phone_number(db:Annotated[Session, Depends(get_db)], user: user_dependency, change_phone:changePhone):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    user_model = db.query(Users).filter(Users.id == user.get('id')).first()
    if user_model is None:
        raise HTTPException(status_code=404, detail="Not Found")

    user_model.phone_number = change_phone.phone_num
    db.add(user_model)
    db.commit()
    return

@router.put("/new_pass", status_code=status.HTTP_204_NO_CONTENT)
async def get_user(user:user_dependency, db:Annotated[Session, Depends(get_db)],user_verification: UserVerification):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    user_model = db.query(Users).filter(Users.id == user.get('id')).first()
    if not bcrypt_context.verify(user_verification.password, user_model.hashed_password):
        raise HTTPException(status_code=401, detail="Error on the password change")
    user_model.hashed_password = bcrypt_context.hash(user_verification.new_pass)
    db.add(user_model)
    db.commit()
    return
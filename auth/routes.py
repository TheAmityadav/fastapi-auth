from fastapi import APIRouter,Depends,HTTPException,status
from .schemas import UserLogin,UserSignup
from .db import get_db
from sqlmodel import Session,select
from .utils import Hasher
from .models import User
import logging

#logging.basicConfig(filename="app.log",filemode="a",encoding="utf-8")


auth = APIRouter(prefix="/auth",tags=["auth"])


@auth.get("/test")
def test():
    return {"msg" : "Hello from auth route"}



@auth.post("/signup")
def signup_user(user_info : UserSignup,db : Session = Depends(get_db)):
    existing_email = db.exec(select(User).where(User.email == user_info.email)).first()
    if existing_email:
        print("Already email exists")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=f"User with email {user_info.email} already exists")
    else:
        hashed_pass = Hasher.hash_pass(user_info.password)
        db_user = User(email=user_info.email,
                        password=hashed_pass)
        
        print(f"Final user info before saving to db {user_info}")
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return {"msg" : "User signup success"}
    
    
    
    

@auth.post("/login")
def login_user(user_info : UserLogin, db : Session = Depends(get_db)):
    login_error = HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="email or password incorrect")
    is_email_exists = db.exec(select(User).where(User.email == user_info.email)).first()
    
    if not is_email_exists:
        raise login_error
    
    is_password_correct = Hasher.verify_pass(user_info.password,is_email_exists.password)
    if not is_password_correct:
        raise login_error
    
    return {"msg" : "Login success"}


from fastapi import APIRouter,Depends,HTTPException,status, Request
from .schemas import UserLogin,UserSignup
from .db import get_db
from sqlmodel import Session,select
from .utils import Hasher, create_access_token
from .models import User
import logging
import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from datetime import datetime,timedelta
from .settings import setting

#logging.basicConfig(filename="app.log",filemode="a",encoding="utf-8")

auth = APIRouter(prefix="/auth",tags=["auth"])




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
    
    data = {"email": is_email_exists.email}
    token = create_access_token(data)
    
    print("exptime is ",token)
    
    return {"token" : token}




async def get_current_user(request: Request,db : Session = Depends(get_db)):
    error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="You are unauthorized")
    auth_header = request.headers.get("Authorization")
    print(f"Auth header is {auth_header}")
    if not auth_header or not auth_header.startswith("jwt"):
        raise error

    token = auth_header.split(" ")[1]
    print(f"Toke is {token}")
    if not token: 
        raise error
    try:
        token_data = jwt.decode(token,setting.SECRET_KEY,algorithms=[setting.ALGORITHM])
        print(f"Token data is {token_data}")
    except ExpiredSignatureError as e:
        print(f"Error 1 {e}")
        raise error
    except InvalidTokenError as e:
        print(f"Error 2 {e}")
        raise error
        
    print(f"Decoded values is {token_data}")
    user_email = token_data.get("email")
    if not user_email:
        raise error
    print("Decoded email is",user_email)
        
    user = db.exec(select(User).where(User.email == user_email)).first()
    if not user:
        raise error        
        
    return user


@auth.get("/is_authenticated")
def is_autheticated(user = Depends(get_current_user)):
    print(f"User we got is {user}")
    return {"authenticated": True}


#Protected route
@auth.get("/test")
def test(user = Depends(get_current_user)):
    return {"msg" : f"Hello {user.email}"}


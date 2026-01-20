from fastapi import APIRouter,Depends,HTTPException,status,Request
from .schemas import UserLogin,UserSignup
from .db import get_db
from sqlmodel import Session,select
from fastapi.security import OAuth2PasswordBearer


auth = APIRouter(prefix="/auth",tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@auth.get("/test")
def test():
    return {"msg" : "Hello from auth route"}

@auth.post("/signup")
def signup_user(user_info : UserSignup,db : Session = Depends(get_db)):
    existing_email = db.exec(select(UserSignup).where(UserSignup.email == user_info.email)).first()
    print(f"existing_email output {existing_email}")
    if existing_email:
        print("Already email exists")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail=f"User with email {user_info.email} already exists")
    else:
        db.add(user_info)
        db.commit()
        return {"msg" : "User signup success"}

@auth.post("/login")
def login_user(user_info : UserLogin, db : Session = Depends(get_db)):
    login_error = HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="email or password incorrect")
    
    print(f"USer info we got {user_info}")
    is_email_exists = db.exec(select(UserSignup).where(UserSignup.email == user_info.email)).first()
    print(f"is_email_exists {is_email_exists}")
    
    if not is_email_exists:
        print("inside if not")
        raise login_error
    
    if is_email_exists.password != user_info.password:
        print("insdie wrong pass")
        raise login_error
    
    return {"msg" : "Login success"}


@auth.get("/items")
def get_items(token : str = Depends(oauth2_scheme)):
    return {"token" : token}
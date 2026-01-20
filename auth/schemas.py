from sqlmodel import SQLModel,Field
from pydantic import EmailStr

class UserSignup(SQLModel,table=True):
    id : int | None = Field(default=None,primary_key=True)
    email : str = Field(unique=True)
    password : str
    
    
class UserLogin(SQLModel):
    email : EmailStr
    password : str

    

    
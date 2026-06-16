from pydantic import BaseModel, EmailStr
from typing import Optional

class PostBase(BaseModel):
    title : str
    content : str 

class PostCreate(PostBase):
    pass

class PostResponse(PostBase):
    id : int
    user : UserResponse

    class Config:
        from_attributes = True

class PostWithMessage(BaseModel):
    message: str
    data: PostResponse

    class Config:
        from_attributes = True

class User(BaseModel):
    email : EmailStr
    password : str

class UserResponse(BaseModel):
    id : int
    email : EmailStr

class UserLogin(BaseModel):
    email : EmailStr
    password : str

class Token(BaseModel):
    access_token : str
    token_type : str

class TokenData(BaseModel):
    id : Optional[int] = None

class Vote(BaseModel):
    post_id : int
    dir : int
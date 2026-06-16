from fastapi import APIRouter, Depends, status, HTTPException, Response
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import get_db
import models
import utils
import oauth2

router = APIRouter(
    prefix = "/login",
    tags = ['Authentication']
)

@router.post("/")
def login(user_credentials : OAuth2PasswordRequestForm = Depends(), db : Session = Depends(get_db)):

    query_object = db.query(models.User).filter(models.User.email == user_credentials.username)
    user = query_object.first()

    if not user:
        raise HTTPException (
            status_code = 403,
            detail = "Invalid Credentials"
        )

    if not utils.verify(user_credentials.password, user.password):
        raise HTTPException (
        status_code = 403,
        detail = "Invalid Credentials"
        )
    
    access_token = oauth2.create_access_token(data = {"user_id" : user.id})

    return {
        "access_token" : access_token,
        "token_type" : "bearer"
    }
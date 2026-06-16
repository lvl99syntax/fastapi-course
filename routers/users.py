from fastapi import Depends, HTTPException, status, APIRouter
from database import get_db
from sqlalchemy.orm import Session

import schemas
import models
import utils

router = APIRouter(
    prefix = "/users",
    tags = ["Users"]
)

#Endpoint to create user
@router.post("/", status_code = status.HTTP_201_CREATED, response_model = schemas.UserResponse)
def create_user(user : schemas.User, db : Session = Depends(get_db)):

    hashed_password = utils.hash(user.password)
    user.password = hashed_password

    new_user = models.User(**user.dict())

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

#Endpoint to retrieve user
@router.get("/", response_model = list[schemas.UserResponse])
def get_user(db : Session = Depends(get_db)):

    user_query = db.query(models.User)
    user = user_query.all()

    if not user:
        raise HTTPException (
            status_code = 404,
            detail = "User not found"
        )
    
    return user

#Endpoint to retrieve user
@router.get("/{id}", response_model = schemas.UserResponse)
def get_user(id : int, db : Session = Depends(get_db)):

    query = db.query(models.User).filter(models.User.id == id)
    user = query.first()

    if not user:
        raise HTTPException (
            status_code = 404,
            detail = "User not found"
        )
    
    return user
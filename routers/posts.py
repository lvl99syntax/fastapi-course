from fastapi import Depends, HTTPException, status, APIRouter
from database import get_db
from sqlalchemy.orm import Session

import schemas
import models
import oauth2


router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)

#Endpoint to retrieve all posts
@router.get("/", response_model = list[schemas.PostResponse])

#db is just a argument that wil later contain the database session.
#: Session is a type hint that says, db is expected to a Session object.
#Depends() is a function that tells fastapi to run the depency function before running the route.
#Here the dependency function is get_db(), that returns a session object which is now stored inside db.
def get_all_posts(db : Session = Depends(get_db), current_user : schemas.TokenData = Depends(oauth2.get_current_user)):

    #This is the ORM query
    #Breakdown of code:
        #db.query(...) = Start a database query
        #models.post = Represents the posts table
        #.all() = Fetch all rows

    #Equivalent SQL query = SELECT * FROM posts

    #db is a Session object.
    #We call .query(...) using db session object.
    #And pass models.Post as the parameter
    #models.Post is your model class
    #At this point only a query object is created.
    #.all() is chained into it, then query is executed and fetches all rows.
    posts = db.query(models.Post).all()
    
    return posts

#Endpoint to create new post
@router.post("/", status_code = status.HTTP_201_CREATED, response_model = schemas.PostWithMessage)
def new_post(post : schemas.PostCreate, db : Session = Depends(get_db), current_user : schemas.TokenData = Depends(oauth2.get_current_user)):

    # new_post = models.Post(title = post.title, content = post.content)
    new_post = models.Post(user_id = current_user.id, **post.dict())

    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return {
        "message" : "New post created successfully",
        "data" : new_post
    }


#Endpoint to retrieve post by id
@router.get("/{id}", response_model = schemas.PostResponse)
def get_post_by_id(id : int, db : Session = Depends(get_db), current_user : schemas.TokenData = Depends(oauth2.get_current_user)):
    
    post = db.query(models.Post).filter(models.Post.id == id).first()

    if post is None:
        raise HTTPException (
            status_code = 404,
            detail = f"Post with id: {id} does not exist"
        )

    return post


#Endpoint to delete post by id
@router.delete("/{id}", status_code = status.HTTP_202_ACCEPTED, response_model = schemas.PostWithMessage)
def delete_post(id : int, db : Session = Depends(get_db), current_user : schemas.TokenData = Depends(oauth2.get_current_user)):

    post = db.query(models.Post).filter(models.Post.id == id).first()

    if post is None:
        raise HTTPException (
            status_code = 404,
            detail = f"Post with id: {id} does not exist"
        )
    
    if post.user_id != current_user.id:
        raise HTTPException (
            status_code = 403,
            detail = "Not authorized to perform requested action"
        )
    
    db.delete(post)
    db.commit()

    return {
        "message" : "Your post has been successfully deleted!",
        "data" : post
    }

#Endpoint to Update a post 
@router.put("/{id}")
def update_post(post : schemas.PostCreate, id : int, db : Session = Depends(get_db), current_user : schemas.TokenData = Depends(oauth2.get_current_user)):

    post_query = db.query(models.Post).filter(models.Post.id == id)

    updated_post = post_query.first()

    if updated_post is None:
        raise HTTPException (
            status_code = 404,
            detail = f"Post with id: {id} is not found"
        )

    if post.user_id != current_user.id:
        raise HTTPException (
            status_code = 403,
            detail = "Not authorized to perform requested action"
        )
    
    post_query.update(post.dict())
    db.commit()

    return {
        "message" : "Your post has been successfully updated!",
        "data" : updated_post
    }

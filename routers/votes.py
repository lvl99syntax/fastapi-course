from fastapi import status, HTTPException, Depends, APIRouter
import schemas, models, oauth2
from sqlalchemy.orm import Session
from database import get_db

router = APIRouter(
    prefix = "/votes",
    tags = ['votes']
)

@router.post("/", status_code = status.HTTP_201_CREATED)
def vote(vote : schemas.Vote, db : Session = Depends(get_db), current_user : schemas.TokenData = Depends(oauth2.get_current_user)):

    post = db.query(models.Post).filter(models.Post.id == vote.post_id).first()

    if not post:
        raise HTTPException (
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Post not found"
        )

    found_vote = db.query(models.Vote).filter(models.Vote.post_id == vote.post_id, models.Vote.user_id == current_user.id).first()
    
    if (vote.dir == 1):
        if found_vote:
            raise HTTPException (
                status_code = status.HTTP_409_CONFLICT,
                detail = "Cannot vote more than once"
            )
        
        new_vote = models.Vote(post_id = vote.post_id, user_id = current_user.id)

        db.add(new_vote)
        db.commit()
        db.refresh(new_vote)

        return {
            "message" : "Successfully added vote"
        }
    
    else:
        if not found_vote:
            raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vote does not exist"
        )

        db.delete(found_vote)
        db.commit()

        return {
            "message": "Successfully removed vote"
        }
        
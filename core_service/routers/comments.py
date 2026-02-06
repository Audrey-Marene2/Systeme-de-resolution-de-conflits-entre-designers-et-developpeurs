from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/comments", tags=["comments"])

class CommentCreate(BaseModel):
    conflit_id: int
    texte: str
    auteur_id: int

COMMENTS = []
NEXT_ID = 1

@router.post("")
def create_comment(comment: CommentCreate):
    global NEXT_ID
    new_comment = {"id": NEXT_ID, **comment.dict()}
    COMMENTS.append(new_comment)
    NEXT_ID += 1
    return new_comment

@router.get("/conflit/{conflit_id}")
def get_comments_by_conflict(conflit_id: int):
    return [c for c in COMMENTS if c["conflit_id"] == conflit_id]

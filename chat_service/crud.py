from sqlalchemy.orm import Session
from . import models, schemas

def get_messages(db: Session, project_id: int):
    return (
        db.query(models.Message)
        .filter(models.Message.project_id == project_id)
        .order_by(models.Message.created_at)
        .all()
    )

def create_message(db: Session, project_id: int, payload: schemas.MessageCreate):
    msg = models.Message(
        project_id=project_id,
        user_id=payload.user_id,
        contenu=payload.contenu
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


def create_ai_message(db: Session, project_id: int, contenu: str):
    ai_message = models.Message(
        project_id=project_id,
        auteur_id=None,
        role="IA",
        contenu=contenu
    )
    db.add(ai_message)
    db.commit()
    db.refresh(ai_message)
    return ai_message

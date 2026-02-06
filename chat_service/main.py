from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from . import models, schemas, crud
from .database import engine, SessionLocal
from .services.ai_client import ask_ai

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Chat Service", version="1.1")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/messages/{project_id}", response_model=list[schemas.MessageOut])
def get_messages(project_id: int, db: Session = Depends(get_db)):
    return crud.get_messages(db, project_id)

@app.post("/messages", response_model=schemas.MessageOut)
def create_message(message: schemas.MessageCreate, db: Session = Depends(get_db)):
    # Créer le message
    msg = crud.create_message(db, message)

    # Si le message contient /ask_ia, appeler le service IA
    if "/ask_ia" in message.contenu.lower():
        history = crud.get_messages(db, message.project_id)
        contexte = "\n".join([f"{m.role or 'user'}: {m.contenu}" for m in history[-5:]])  # gère role None
        ai_reply = ask_ai(contexte)
        crud.create_ai_message(db, message.project_id, ai_reply)

    return msg


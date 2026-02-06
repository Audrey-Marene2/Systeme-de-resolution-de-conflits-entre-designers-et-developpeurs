from fastapi import HTTPException
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from core_service import crud, models

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_project_password(db: Session, project_id: int, password: str):
    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Projet introuvable")
    if not project.password_hash:
        raise HTTPException(status_code=400, detail="Projet sans mot de passe défini")
    if not pwd_context.verify(password, project.password_hash):
        raise HTTPException(status_code=401, detail="Mot de passe incorrect")
    return True

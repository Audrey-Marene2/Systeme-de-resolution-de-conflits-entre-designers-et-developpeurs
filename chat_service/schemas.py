#valide les entrées/sorties d’API pour les messages dans un service de chat
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class MessageBase(BaseModel):
    project_id: int
    auteur_id: int
    role: str
    contenu: str
    created_at: datetime

    class Config:
        orm_mode = True  # pour permettre la conversion depuis SQLAlchemy


class MessageCreate(BaseModel):
    project_id: Optional[int] = None  # optionnel car passé dans l'URL
    user_id: int
    contenu: str


class MessageOut(BaseModel):
    id: int
    project_id: int
    auteur_id: int
    role: Optional[str] = None          # peut être None si pas défini
    contenu: str
    created_at: datetime                # toujours présent grâce à server_default=func.now()
    
    class Config:
        orm_mode = True                 # permet de retourner directement un objet SQLAlchemy

# schemas.py Pydantic assure que les requêtes ont les bons champs et formate les réponses.
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime



# ---------- Users ----------
class UserCreate(BaseModel):
    nom: str
    email: Optional[str] = None
    role: Optional[str] = None

class UserOut(BaseModel):
    id: int
    nom: str
    email: Optional[str] = None
    role: Optional[str] = None

    class Config:
        orm_mode = True

# ---------- Projects ----------
class ProjectCreate(BaseModel):
    slug: str
    nom: str
    description: Optional[str] = None
    password: str  # le mot de passe brut vient du frontend
    created_by: Optional[int] = None


class ProjectOut(BaseModel):
    id: int
    slug: str
    nom: str
    description: Optional[str]

    class Config:
        orm_mode = True

# ---------- Conflict ----------
class ConflictCreate(BaseModel):
    titre: str
    description: str
    auteur_id: Optional[int] = None
    categorie: Optional[str] = None

class ConflictOut(BaseModel):
    id: int
    project_id: int
    titre: str
    description: str
    statut: str
    auteur_id: int
    auteur_nom: Optional[str]  # ← AJOUT IMPORTANT
    created_at: datetime


    class Config:
        orm_mode = True

# ---------- Solution ----------
class SolutionCreate(BaseModel):
    texte: str
    auteur_id: Optional[int] = None
    score_ia: Optional[int] = 0

class SolutionOut(BaseModel):
    id: int
    conflict_id: int
    texte: str
    votes_up: int
    votes_down: int
    accepted: bool
    score_ia: int
    score_humain: int

    class Config:
        orm_mode = True

# ---------- Comment ----------
class CommentCreate(BaseModel):
    texte: str
    auteur_id: Optional[int] = None
    rating: Optional[int] = None

class CommentOut(BaseModel):
    id: int
    texte: str
    rating: Optional[int]

    class Config:
        orm_mode = True
 # ---------- Message ----------

class MessageCreate(BaseModel):
    contenu: str
    project_id: int
    user_id: int

class MessageOut(BaseModel):
    id: int
    contenu: str
    project_id: int
    user_id: int
    user_nom: Optional[str] = None
    user_role: Optional[str] = None
    timestamp: datetime

    class Config:
        orm_mode = True

# class MessageOut(BaseModel):
#     id: int
#     project_id: int
#     auteur_id: int
#     contenu: str
#     timestamp: Optional[datetime] = None  

#     class Config:
#         orm_mode = True
# schemas.py

class MessageImageCreate(BaseModel):
    file_name: str
    file_path: str


class MessageImageOut(BaseModel):
    id: int
    file_name: str
    file_path: str
    uploaded_at: datetime

    class Config:
        orm_mode = True


# mise à jour MessageOut pour inclure les images :
class MessageOut(BaseModel):
    id: int
    contenu: str
    timestamp: datetime
    user_id: int
    user_nom: str
    user_role: str
    images: Optional[List[MessageImageOut]] = []  

    class Config:
        orm_mode = True


from pydantic import BaseModel
from datetime import datetime
# schemas.py Pydantic assure que les requêtes ont les bons champs et formate les réponses.
class MessageOut(BaseModel):
    id: int
    contenu: str
    timestamp: datetime
    user_id: int
    user_nom: str
    user_role: str

    class Config:
        orm_mode = True

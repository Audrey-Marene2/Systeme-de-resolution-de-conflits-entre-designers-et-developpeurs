# crud.py fonctions réutilisables pour créer/lister/procéder aux actions. On a gardé la logique simple — on améliorera ensuite.
from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models, schemas
from .models import Message
from passlib.context import CryptContext
from typing import Optional
from pathlib import Path
from fastapi import UploadFile
import shutil
import re
import unicodedata

UPLOAD_DIR = Path("uploads/messages")  # dossier local pour les images
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
# ----- Users -----
def create_user(db: Session, user: schemas.UserCreate):
    u = models.User(nom=user.nom, email=user.email, role=user.role)
    db.add(u)
    db.commit()
    db.refresh(u)
    return u

# ----- Projects -----

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_project(db: Session, payload: schemas.ProjectCreate):
    # 🔹 Génère le hash du mot de passe avant de sauvegarder
    hashed_password = pwd_context.hash(payload.password)

    db_project = models.Project(
        slug=payload.slug,
        nom=payload.nom,
        description=payload.description,
        password_hash=hashed_password,  # ⬅️ stocke le hash ici
        created_by=payload.created_by
    )

    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


def list_projects(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Project).offset(skip).limit(limit).all()

def get_project(db: Session, project_id: int):
    return db.query(models.Project).filter(models.Project.id == project_id).first()

def get_project_by_slug(db: Session, slug: str):
    return db.query(models.Project).filter(models.Project.slug == slug).first()

# ----- Conflicts -----
def create_conflict(db, project_id, payload):
    conflict = models.Conflict(
        project_id=project_id,
        titre=payload.titre,
        description=payload.description,
        auteur_id=payload.auteur_id,
        categorie=payload.categorie
    )
    db.add(conflict)
    db.commit()
    db.refresh(conflict)

    # Enrichir la base IA
    enrich_ai_json(description=conflict.description)

    return conflict


def list_conflicts(db: Session, project_id: int, category: str = None, auteur_id: int = None, statut: str = None):
    # On fait un JOIN entre Conflict et User pour récupérer le nom de l’auteur
    q = (
        db.query(models.Conflict, models.User.nom.label("auteur_nom"))
        .join(models.User, models.User.id == models.Conflict.auteur_id)
        .filter(models.Conflict.project_id == project_id)
    )

    if category:
        q = q.filter(models.Conflict.categorie.ilike(f"%{category}%"))
    if auteur_id:
        q = q.filter(models.Conflict.auteur_id == auteur_id)
    if statut:
        q = q.filter(models.Conflict.statut == statut)

    q = q.order_by(models.Conflict.created_at.desc())

    # On renvoie des dicts combinant les infos du conflit + le nom de l’auteur
    results = []
    for c, auteur_nom in q.all():
        data = c.__dict__.copy()
        data["auteur_nom"] = auteur_nom
        results.append(data)

    return results


def get_conflict(db: Session, conflict_id: int):
    return db.query(models.Conflict).filter(models.Conflict.id == conflict_id).first()

# ----- Solutions -----
def create_solution(db, conflict_id, payload):
    solution = models.Solution(
        conflict_id=conflict_id,
        texte=payload.texte,
        auteur_id=payload.auteur_id,
        score_ia=payload.score_ia or 0
    )
    db.add(solution)
    db.commit()
    db.refresh(solution)

    # Enrichir la base IA avec la solution liée
    conflict = db.query(models.Conflict).filter(models.Conflict.id == conflict_id).first()
    if conflict:
        enrich_ai_json(description=conflict.description, solution=solution.texte)

    return solution



def list_solutions(db: Session, conflict_id: int):
    return db.query(models.Solution).filter(models.Solution.conflict_id == conflict_id).order_by(models.Solution.created_at.desc()).all()

def vote_solution(db: Session, solution_id: int, vote: int):
    s = db.query(models.Solution).filter(models.Solution.id == solution_id).first()
    if not s:
        return None
    if vote > 0:
        s.votes_up = s.votes_up + 1
    else:
        s.votes_down = s.votes_down + 1
    # mettre à jour score_humain (simple calcul)
    s.score_humain = (s.votes_up - s.votes_down)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

def accept_solution(db: Session, solution_id: int):
    s = db.query(models.Solution).filter(models.Solution.id == solution_id).first()
    if not s:
        return None
    # marquer accepted et changer statut du conflit
    s.accepted = True
    conflict = db.query(models.Conflict).filter(models.Conflict.id == s.conflict_id).first()
    if conflict:
        conflict.statut = "clos"
        db.add(conflict)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

# ----- Comments -----
def add_comment(db: Session, solution_id: int, comment: schemas.CommentCreate):
    c = models.Comment(solution_id=solution_id, auteur_id=comment.auteur_id, texte=comment.texte, rating=comment.rating)
    db.add(c)
    db.commit()
    db.refresh(c)
    # update solution score_humain simple: add rating if present
    if comment.rating:
        s = db.query(models.Solution).filter(models.Solution.id == solution_id).first()
        if s:
            s.score_humain = s.score_humain + comment.rating
            db.add(s)
            db.commit()
            db.refresh(s)
    return c

# ----- Stats -----
def stats_for_project(db: Session, project_id: int):
    total_conflicts = db.query(models.Conflict).filter(models.Conflict.project_id == project_id).count()
    top_categories = db.query(models.Conflict.categorie, func.count(models.Conflict.categorie).label("cnt")) \
                       .filter(models.Conflict.project_id == project_id) \
                       .group_by(models.Conflict.categorie).order_by(func.count(models.Conflict.categorie).desc()).limit(10).all()
    top_solutions = db.query(models.Solution.texte, func.count(models.Solution.id).label("cnt")) \
                      .join(models.Conflict, models.Solution.conflict_id == models.Conflict.id) \
                      .filter(models.Conflict.project_id == project_id) \
                      .group_by(models.Solution.texte).order_by(func.count(models.Solution.id).desc()).limit(10).all()
    return {
        "total_conflicts": total_conflicts,
        "top_categories": [{"categorie": c[0], "count": c[1]} for c in top_categories],
        "top_solutions": [{"texte": s[0], "count": s[1]} for s in top_solutions]
    }


# def create_message(db: Session, message: schemas.MessageCreate):
#     db_message = models.Message(**message.dict())
#     db.add(db_message)
#     db.commit()
#     db.refresh(db_message)

#     # Ajouter les infos user pour le response_model
#     db_message.user_nom = db_message.user.nom
#     db_message.user_role = db_message.user.role

#     return db_message
def create_message(db: Session, message: schemas.MessageCreate):
    db_message = models.Message(**message.dict())
    db.add(db_message)
    db.commit()
    db.refresh(db_message)

    db_message.user_nom = db_message.user.nom
    db_message.user_role = db_message.user.role
    return db_message

def add_message_image(db: Session, message_id: int, file: UploadFile):
    """Sauvegarde l'image sur disque et ajoute son enregistrement"""
    from .models import MessageImage

    safe_name = sanitize_filename(file.filename)
    file_path = UPLOAD_DIR / safe_name

    with open(file_path, "wb") as f:
        f.write(file.file.read())

    image = MessageImage(
        message_id=message_id,
        file_name=safe_name,
        file_path=str(file_path),
    )
    db.add(image)
    db.commit()
    db.refresh(image)

    # URL complète (tu ajusteras selon ton port)
    image_url = f"http://127.0.0.1:8000/messages/images/{safe_name}"
    return {"id": image.id, "image_url": image_url, "file_name": safe_name}

def list_messages_for_project(db, project_id: int):
    messages = (
        db.query(models.Message)
        .options(joinedload(models.Message.user))  # charge aussi l'utilisateur
        .filter(models.Message.project_id == project_id)
        .order_by(models.Message.timestamp.asc())
        .all()
    )

    # on reformate les données pour inclure nom et rôle
    return [
        {
            "id": m.id,
            "contenu": m.contenu,
            "timestamp": m.timestamp,
            "user_id": m.user_id,
            "user_nom": m.user.nom if m.user else "Inconnu",
            "user_role": m.user.role if m.user else "N/A"
        }
        for m in messages
    ]
from sqlalchemy.orm import joinedload

def get_chat_messages(db: Session, project_id: int):
    messages = (
        db.query(models.Message)
        .filter(models.Message.project_id == project_id)
        .order_by(models.Message.timestamp)
        .all()
    )

    result = []
    for m in messages:
        result.append({
            "id": m.id,
            "contenu": m.contenu,
            "timestamp": m.timestamp,
            "user_id": m.user.id if m.user else None,
            "user_nom": m.user.nom if m.user else None,
            "user_role": m.user.role if m.user else None
        })
    return result

import json
from pathlib import Path

def append_to_ai_dataset(entry: dict):
    dataset_path = Path("ai_knowledge.json")
    if dataset_path.exists():
        with open(dataset_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = []

    data.append(entry)

    with open(dataset_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def append_to_ai_dataset(entry: dict):
    dataset_path = Path("ai_knowledge.json")
    if dataset_path.exists():
        with open(dataset_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = []

    data.append(entry)

    with open(dataset_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def enrich_ai_json(description: str, solution: Optional[str] = None):
    """Ajoute ou met à jour un conflit/solution dans le fichier JSON de base IA."""
    BASE_DIR = Path(__file__).resolve().parent  # -> core_service/
    ai_json_path = BASE_DIR / "data" / "ai_knowledge.json"


    if ai_json_path.exists():
        with open(ai_json_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = {"conflits": []}
    else:
        data = {"conflits": []}

    # Vérifie si le conflit existe déjà
    for c in data["conflits"]:
        if c["description"].strip().lower() == description.strip().lower():
            if solution and solution not in c["solutions"]:
                c["solutions"].append(solution)
            break
    else:
        # Nouveau conflit
        data["conflits"].append({
            "description": description,
            "solutions": [solution] if solution else []
        })

    # Sauvegarde
    with open(ai_json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def sanitize_filename(filename: str) -> str:
    """
    Nettoie le nom du fichier : supprime les accents, espaces, caractères spéciaux
    """
    filename = unicodedata.normalize('NFKD', filename).encode('ascii', 'ignore').decode('ascii')
    filename = re.sub(r'[^A-Za-z0-9._-]', '_', filename)
    return filename
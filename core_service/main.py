# main.py  endpoints REST essentiels pour gérer projets, conflits, solutions, commentaires et stats.cd
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from .ai_utils import find_similar_conflicts
from . import models, schemas, crud
from .database import engine, Base, get_db
from fastapi import Body
from .crud import add_message_image, UPLOAD_DIR
from fastapi import File, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import text
from fastapi import Form




# Créer les tables si elles n'existent pas (utile si tu n'as pas exécuté init.sql)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ArtCollab Core Service - MVP")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # en dev : tout autoriser
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- Projects ----------
@app.post("/projects", response_model=schemas.ProjectOut)
def create_project(payload: schemas.ProjectCreate, db: Session = Depends(get_db)):
    if crud.get_project_by_slug(db, payload.slug):
        raise HTTPException(status_code=400, detail="Slug de projet déjà utilisé")
    p = crud.create_project(db, payload)
    return p

@app.get("/projects", response_model=List[schemas.ProjectOut])
def list_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.list_projects(db, skip=skip, limit=limit)

@app.get("/projects/{project_id}", response_model=schemas.ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db)):
    p = crud.get_project(db, project_id)
    if not p:
        raise HTTPException(status_code=404, detail="Projet non trouvé")
    return p

# ---------- Conflicts ----------
@app.post("/projects/{project_id}/conflicts", response_model=schemas.ConflictOut)
def create_conflict(project_id: int, payload: schemas.ConflictCreate, db: Session = Depends(get_db)):
    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Projet non trouvé")
    c = crud.create_conflict(db, project_id, payload)
    return c

@app.get("/projects/{project_id}/conflicts", response_model=List[schemas.ConflictOut])
def list_conflicts(
    project_id: int,
    category: Optional[str] = Query(None),
    auteur_id: Optional[int] = Query(None),
    statut: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    return crud.list_conflicts(db, project_id, category=category, auteur_id=auteur_id, statut=statut)

@app.get("/conflicts/{conflict_id}", response_model=schemas.ConflictOut)
def get_conflict(conflict_id: int, db: Session = Depends(get_db)):
    conflict = db.query(models.Conflict).filter(models.Conflict.id == conflict_id).first()
    if not conflict:
        raise HTTPException(status_code=404, detail="Conflit non trouvé")

    auteur = db.query(models.User).filter(models.User.id == conflict.auteur_id).first()
    return {
        "id": conflict.id,
        "titre": conflict.titre,
        "description": conflict.description,
        "statut": conflict.statut,
        "auteur": auteur.nom if auteur else "Inconnu",
        "created_at": conflict.created_at,
    }


# ---------- Solutions ----------
@app.post("/conflicts/{conflict_id}/solutions", response_model=schemas.SolutionOut)
def create_solution(conflict_id: int, payload: schemas.SolutionCreate, db: Session = Depends(get_db)):
    conflict = crud.get_conflict(db, conflict_id)
    if not conflict:
        raise HTTPException(status_code=404, detail="Conflit non trouvé")
    s = crud.create_solution(db, conflict_id, payload)
    return s

@app.get("/conflicts/{conflict_id}/solutions", response_model=List[schemas.SolutionOut])
def list_solutions(conflict_id: int, db: Session = Depends(get_db)):
    conflict = db.query(models.Conflict).filter(models.Conflict.id == conflict_id).first()
    if not conflict:
        raise HTTPException(status_code=404, detail="Conflit non trouvé")

    return crud.list_solutions(db, conflict_id)


@app.post("/solutions/{solution_id}/vote", response_model=schemas.SolutionOut)
def vote_solution(solution_id: int, vote: int = Query(..., description="1 pour upvote, -1 pour downvote"), db: Session = Depends(get_db)):
    s = crud.vote_solution(db, solution_id, vote)
    if not s:
        raise HTTPException(status_code=404, detail="Solution non trouvée")
    return s

@app.post("/solutions/{solution_id}/accept", response_model=schemas.SolutionOut)
def accept_solution(solution_id: int, db: Session = Depends(get_db)):
    s = crud.accept_solution(db, solution_id)
    if not s:
        raise HTTPException(status_code=404, detail="Solution non trouvée")
    return s

# ---------- Comments ----------
@app.post("/solutions/{solution_id}/comments", response_model=schemas.CommentOut)
def add_comment(solution_id: int, payload: schemas.CommentCreate, db: Session = Depends(get_db)):
    # vérifier existence de la solution
    sol = db.query(models.Solution).filter(models.Solution.id == solution_id).first()
    if not sol:
        raise HTTPException(status_code=404, detail="Solution non trouvée")
    c = crud.add_comment(db, solution_id, payload)
    return c

# ---------- Stats ----------
@app.get("/projects/{project_id}/stats")
def project_stats(project_id: int, db: Session = Depends(get_db)):
    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Projet non trouvé")
    return crud.stats_for_project(db, project_id)

# ----------users-----------
@app.post("/users", response_model=schemas.UserOut)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    # Vérifie si le nom existe déjà
    existing = db.query(models.User).filter(models.User.nom == payload.nom).first()
    if existing:
        return existing

    user = models.User(nom=payload.nom, email=payload.email, role=payload.role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# ---------- Messages ----------
@app.get("/projects/{project_id}/messages")
def list_messages(project_id: int, db: Session = Depends(get_db)):
    """Récupère tous les messages d’un projet (avec images et auteurs)"""
    query = text("""
        SELECT 
            m.id,
            m.project_id,
            m.user_id,
            u.nom AS user_nom,
            u.role AS user_role,
            m.contenu,
            m.timestamp,
            mi.file_name,
            mi.file_path,
            CASE 
                WHEN mi.file_name IS NOT NULL 
                THEN CONCAT('http://127.0.0.1:8000/messages/images/', mi.file_name)
                ELSE NULL
            END AS image_url
        FROM messages m
        LEFT JOIN users u ON m.user_id = u.id
        LEFT JOIN message_images mi ON m.id = mi.message_id
        WHERE m.project_id = :pid
        ORDER BY m.timestamp ASC
    """)
    messages = db.execute(query, {"pid": project_id}).mappings().all()
    return messages


# ---------- Envoyer un message (texte, image ou les deux) ----------
@app.post("/projects/{project_id}/messages")
async def send_message(
    project_id: int,
    auteur_id: int = Form(...),
    contenu: str = Form(None),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    """Permet d'envoyer un message texte, une image ou les deux"""
    if not contenu and not image:
        raise HTTPException(status_code=400, detail="Message vide.")

    # 1️⃣ Crée le message texte s’il y en a un
    message = None
    if contenu:
        data = {"project_id": project_id, "user_id": auteur_id, "contenu": contenu, "role": "user"}
        message = crud.create_message(db, schemas.MessageCreate(**data))

    # 2️⃣ Si une image est jointe
    image_url = None
    if image:
        # Si aucun message texte n’a été créé, on en crée un vide
        if not message:
            data = {"project_id": project_id, "user_id": auteur_id, "contenu": "", "role": "user"}
            message = crud.create_message(db, schemas.MessageCreate(**data))

        image_record = add_message_image(db, message.id, image)
        image_url = f"http://127.0.0.1:8000/messages/images/{image_record['file_name']}"

    return {
        "id": message.id,
        "contenu": message.contenu,
        "image_url": image_url,
        "message": "Message envoyé avec succès"
    }


# ---------- AI Conflict Matching  ----------

@app.post("/ai/analyze_conflict")
def analyze_conflict(payload: dict = Body(...)):
    description = payload.get("description", "").strip()

    if not description:
        return {"error": "La description est vide."}

    # 🔍 Cherche dans ton fichier JSON (c’est ce que tu fais déjà)
    best_conflict, score, similars = find_similar_conflicts(description, threshold=0.75)

    if not best_conflict:
        return {
            "match_found": False,
            "score": round(score, 3),
            "message": "Aucune correspondance trouvée dans la base IA"
        }

    solutions = best_conflict.get("solutions", [])
    return {
        "match_found": True,
        "score": round(score, 3),
        "description": best_conflict.get("description"),
        "solutions": solutions,
        "similars": similars
    }

    
# @app.post("/conflicts/{conflict_id}/resolve")
# def resolve_conflict(conflict_id: int, user_id: int, db: Session = Depends(get_db)):
#     conflict = db.query(models.Conflict).filter(models.Conflict.id == conflict_id).first()
#     if not conflict:
#         raise HTTPException(status_code=404, detail="Conflit non trouvé")
#     if conflict.auteur_id != user_id:
#         raise HTTPException(status_code=403, detail="Seul l'auteur peut marquer comme résolu")
#     conflict.statut = "résolu"
#     db.commit()
#     return {"message": "Conflit marqué comme résolu."}

# ---------- Mise à jour du statut d’un conflit ----------
@app.put("/conflicts/{conflict_id}/status")
def update_conflict_status(conflict_id: int, new_status: str, user_id: int, db: Session = Depends(get_db)):
    conflict = db.query(models.Conflict).filter(models.Conflict.id == conflict_id).first()
    if not conflict:
        raise HTTPException(status_code=404, detail="Conflit non trouvé")

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")

    # 🔒 Seul le créateur du conflit peut le modifier
    if user.id != conflict.auteur_id:
        raise HTTPException(status_code=403, detail="Seul le créateur du conflit peut modifier son statut.")

    # Met à jour le statut
    conflict.statut = new_status
    db.commit()
    db.refresh(conflict)

    return {"message": f"Statut mis à jour vers '{new_status}'", "conflict_id": conflict.id}



from core_service.security import verify_project_password
@app.post("/projects/{project_id}/verify_password")
def verify_password_route(project_id: int, password: str = Query(...), db: Session = Depends(get_db)):
    verify_project_password(db, project_id, password)
    return {"success": True, "message": "Mot de passe correct"}

@app.post("/messages/{message_id}/images", response_model=schemas.MessageImageOut)
def upload_message_image(message_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload une image pour un message donné"""
    message = db.query(models.Message).filter(models.Message.id == message_id).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message non trouvé")
    return add_message_image(db, message_id, file)

@app.get("/messages/images/{image_name}")
def get_message_image(image_name: str):
    """Récupère le fichier image sur le disque"""
    file_path = UPLOAD_DIR / image_name
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Image non trouvée")
    return FileResponse(file_path)

@app.post("/projects/{project_id}/chat")
async def send_chat_message(
    project_id: int,
    auteur_id: int = Form(...),
    contenu: str = Form(None),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    """Endpoint pour envoyer un message (texte, image ou les deux)"""
    if not contenu and not image:
        raise HTTPException(status_code=400, detail="Message vide.")

    # 1️⃣ Création du message texte s’il y en a un
    message = None
    if contenu:
        data = {"project_id": project_id, "user_id": auteur_id, "contenu": contenu, "role": "user"}
        message = crud.create_message(db, schemas.MessageCreate(**data))

    # 2️⃣ Si une image est jointe
    image_url = None
    if image:
        # Si aucun message texte, on crée un message vide pour y associer l’image
        if not message:
            data = {"project_id": project_id, "user_id": auteur_id, "contenu": "", "role": "user"}
            message = crud.create_message(db, schemas.MessageCreate(**data))

        image_record = add_message_image(db, message.id, image)
        image_url = f"/messages/images/{image_record.file_name}"

    return {
        "message": "Message envoyé avec succès",
        "id": message.id,
        "contenu": message.contenu,
        "image_url": image_url
    }
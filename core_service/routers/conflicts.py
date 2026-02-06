from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/conflicts", tags=["conflicts"])

# === MODELES ===
class ConflictCreate(BaseModel):
    project_id: int
    titre: str
    description: str
    auteur_id: int

class Conflict(BaseModel):
    id: int
    project_id: int
    titre: str
    description: str
    auteur_id: int

# === STOCKAGE SIMPLIFIÉ EN MÉMOIRE ===
CONFLICTS = []
NEXT_ID = 1

# === ROUTES ===
@router.post("")
def create_conflict(conflict: ConflictCreate):
    global NEXT_ID
    new_conflict = {"id": NEXT_ID, **conflict.dict()}
    CONFLICTS.append(new_conflict)
    NEXT_ID += 1
    return new_conflict

@router.get("/project/{project_id}")
def get_conflicts_by_project(project_id: int):
    return [c for c in CONFLICTS if c["project_id"] == project_id]

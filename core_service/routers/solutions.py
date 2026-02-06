from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/solutions", tags=["solutions"])

# === MODELES ===
class SolutionCreate(BaseModel):
    conflit_id: int
    texte: str
    auteur_id: int

SOLUTIONS = []
NEXT_ID = 1

@router.post("")
def create_solution(sol: SolutionCreate):
    global NEXT_ID
    new_solution = {"id": NEXT_ID, **sol.dict()}
    SOLUTIONS.append(new_solution)
    NEXT_ID += 1
    return new_solution

@router.get("/conflit/{conflit_id}")
def get_solutions_by_conflict(conflit_id: int):
    return [s for s in SOLUTIONS if s["conflit_id"] == conflit_id]

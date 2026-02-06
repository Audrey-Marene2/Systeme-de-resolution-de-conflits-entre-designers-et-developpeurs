from sentence_transformers import SentenceTransformer, util
import numpy as np
from sentence_transformers import SentenceTransformer, util
import json
from pathlib import Path

model = SentenceTransformer("all-MiniLM-L6-v2")

_model = SentenceTransformer("all-MiniLM-L6-v2")

def find_similar_conflicts(new_text, threshold=0.75):
    data = load_ai_knowledge()
    print(f"[ℹ️] {len(data)} conflits chargés depuis la base IA")
    if not data:
        print("[⚠️] Base IA vide ou non chargée")
        return None, 0, []

    descriptions = [c["description"] for c in data if "description" in c]
    embs = _model.encode(descriptions, convert_to_tensor=True)
    new_emb = _model.encode(new_text, convert_to_tensor=True)

    cos_scores = util.cos_sim(new_emb, embs)[0].cpu().numpy()

    ranked = sorted(
        [(data[i], float(cos_scores[i])) for i in range(len(cos_scores))],
        key=lambda x: x[1],
        reverse=True
    )

    similars = [
        {"description": c["description"], "score": round(s, 3), "solutions": c.get("solutions", [])}
        for c, s in ranked if s >= threshold
    ]

    # bien extraire l’objet conflit et non la paire
    if ranked:
        best_conflict_data, best_score = ranked[0]
    else:
        best_conflict_data, best_score = None, 0

    return best_conflict_data, best_score, similars







def compute_similarity_scores(conflicts, description: str):
    """Renvoie les scores de similarité entre un texte et une liste de conflits."""
    new_emb = model.encode(description, convert_to_tensor=True)
    results = []

    for c in conflicts:
        score = util.cos_sim(new_emb, model.encode(c.description, convert_to_tensor=True)).item()
        results.append({
            "id": c.id,
            "titre": c.titre,
            "description": c.description,
            "score": round(score, 3)
        })

    # Trie les conflits du plus similaire au moins similaire
    results.sort(key=lambda x: x["score"], reverse=True)
    return results


def suggest_solutions(db, project_id: int, new_text: str):
    """
    Suggère des solutions existantes basées sur des conflits similaires.
    Retourne (solutions, score)
    """
    from . import models

    conflicts = db.query(models.Conflict).filter(models.Conflict.project_id == project_id).all()
    best_conflict, score = find_similar_conflicts(conflicts, new_text)
    if best_conflict and best_conflict.solutions:
        return best_conflict.solutions, score
    return [], score

def load_ai_knowledge():
    dataset_path = Path(__file__).resolve().parent.parent / "core_service" / "data" / "ai_knowledge.json"
    if not dataset_path.exists():
        print(f"[⚠️] Fichier IA introuvable : {dataset_path}")
        return {"conflits": []}
    with open(dataset_path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return data.get("conflits", [])
        except json.JSONDecodeError:
            print("[⚠️] Erreur de lecture du JSON IA")
            return {"conflits": []}


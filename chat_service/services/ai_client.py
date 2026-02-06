import os
import requests
from dotenv import load_dotenv

load_dotenv()
IA_SERVICE_URL = os.getenv("IA_SERVICE_URL")

def ask_ai(contexte: str):
    """
    Envoie le contexte à l'IA et récupère la réponse
    """
    if not IA_SERVICE_URL:
        raise ValueError("IA_SERVICE_URL non configurée dans le .env")

    url = f"{IA_SERVICE_URL}/analyze"
    payload = {"text": contexte, "top_k": 3}
    headers = {"Content-Type": "application/json"}

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
        # On récupère le texte de la première solution
        if data and isinstance(data, list):
            top_solution = data[0]["solutions"][0]["texte"]
            return f"Suggestion de l'IA : {top_solution}"
        else:
            return "Aucune solution pertinente trouvée par l'IA."
    except Exception as e:
        return f"Erreur lors de la communication avec l'IA : {e}"

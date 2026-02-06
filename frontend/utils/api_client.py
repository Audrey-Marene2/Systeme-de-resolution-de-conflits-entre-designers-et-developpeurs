import os
import requests
import streamlit as st
from dotenv import load_dotenv

# Charger les variables du fichier .env
load_dotenv()

# Récupération dynamique des URLs depuis le .env
CORE_URL = os.getenv("CORE_SERVICE_URL", "http://127.0.0.1:8000")
CHAT_URL = os.getenv("CHAT_SERVICE_URL", "http://127.0.0.1:8002")
IA_URL = os.getenv("IA_SERVICE_URL", "http://127.0.0.1:8001")

# ---------- USERS ----------
def create_user(nom: str, email: str = None, role: str = None):
    """Crée un utilisateur dans le core_service et retourne l’objet créé"""
    payload = {"nom": nom, "email": email, "role": role}
    try:
        r = requests.post(f"{CORE_URL}/users", json=payload)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Erreur création utilisateur : {e}")
        return None


# ---------- PROJECTS ----------
def get_projects():
    """Récupère la liste des projets"""
    try:
        r = requests.get(f"{CORE_URL}/projects")
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Erreur récupération projets : {e}")
        return []


def create_project(nom, description=None, password=None, created_by=None):
    """Crée un projet dans le core_service"""
    slug = nom.lower().replace(" ", "-")
    payload = {
        "slug": slug,
        "nom": nom,
        "description": description,
        "password": password,
        "created_by": created_by
    }
    try:
        r = requests.post(f"{CORE_URL}/projects", json=payload)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Erreur création projet : {e}")
        return None


# ---------- CHAT ----------
def get_chat_messages(project_id):
    """Récupère les messages du chat d’un projet"""
    try:
        r = requests.get(f"{CORE_URL}/projects/{project_id}/messages")
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Erreur récupération messages : {e}")
        return []


def send_chat_message(project_id, user_id, contenu):
    """Envoie un nouveau message dans le chat"""
    payload = {
        "project_id": project_id,
        "user_id": user_id,
        "contenu": contenu
    }
    try:
        r = requests.post(f"{CORE_URL}/projects/{project_id}/messages", json=payload)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Erreur envoi message : {e}")
        return None

import streamlit as st

def init_session():
    """Initialise les variables de session si elles n’existent pas encore"""
    if "user" not in st.session_state:
        st.session_state.user = None
    if "project" not in st.session_state:
        st.session_state.project = None


def login_user(nom, role, user_id=None):
    """Stocke l'utilisateur connecté dans la session"""
    st.session_state.user = {
        "id": user_id,
        "nom": nom,
        "role": role
    }


def logout_user():
    """Déconnecte l’utilisateur"""
    st.session_state.user = None


def set_project(project):
    """Associe le projet courant à la session"""
    st.session_state.project = project


def clear_project():
    """Dissocie le projet courant"""
    st.session_state.project = None

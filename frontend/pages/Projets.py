# frontend/pages/Projets.py
import streamlit as st
import requests
from utils.session_manager import init_session, set_project

API_URL = "http://localhost:8000"  # ⚠️ adapte si ton backend tourne ailleurs

def main():
    st.title("📁 Gestion des projets")
    init_session()

    user = st.session_state.user
    if not user:
        st.warning("Veuillez d'abord vous connecter.")
        st.stop()

    # --- Création d’un nouveau projet ---
    st.subheader("🔹 Créer un nouveau projet")
    with st.form("create_project"):
        nom = st.text_input("Nom du projet")
        description = st.text_area("Description")
        password = st.text_input("Mot de passe du projet", type="password")
        create = st.form_submit_button("Créer le projet")

        if create:
            if not nom.strip():
                st.warning("Veuillez entrer un nom de projet.")
            else:
                slug = nom.lower().replace(" ", "-")
                data = {
                    "slug": slug,
                    "nom": nom,
                    "description": description,
                    "password": password,
                    "created_by": user.get("id", 1)
                }

                try:
                    resp = requests.post(f"{API_URL}/projects", json=data)
                    if resp.status_code in [200, 201]:
                        st.success(f"✅ Projet '{nom}' créé avec succès !")
                    else:
                        st.error(f"❌ Erreur : {resp.json().get('detail', 'Impossible de créer le projet.')}")

                except Exception as e:
                    st.error(f"Erreur de connexion au serveur : {e}")

    # --- Rejoindre un projet existant (sans liste) ---
    st.subheader("🔹 Rejoindre un projet existant")
    project_name = st.text_input("Nom du projet à rejoindre")
    password_entry = st.text_input("Mot de passe du projet", type="password")
    join = st.button("Rejoindre le projet")

    if join:
        if not project_name.strip():
            st.warning("Veuillez entrer le nom du projet.")
            return

        try:
            # 🔎 Cherche le projet correspondant
            resp = requests.get(f"{API_URL}/projects")
            if resp.status_code == 200:
                projets = resp.json()
                projet = next((p for p in projets if p["nom"].lower() == project_name.lower()), None)

                if not projet:
                    st.error("❌ Projet introuvable.")
                    return

                # 🔒 Vérifie le mot de passe
                verify_resp = requests.post(
                    f"{API_URL}/projects/{projet['id']}/verify_password",
                    params={"password": password_entry}
                )
                if verify_resp.status_code == 200:
                    st.success(f"🔓 Connecté au projet '{project_name}'")
                    set_project(projet)
                    st.switch_page("pages/Chat.py")
                elif verify_resp.status_code == 401:
                    st.error("❌ Mot de passe incorrect.")
                else:
                    st.error("Erreur lors de la vérification du mot de passe.")

            else:
                st.error("Impossible de récupérer la liste des projets.")

        except Exception as e:
            st.error(f"Erreur de connexion au serveur : {e}")

if __name__ == "__main__":
    main()

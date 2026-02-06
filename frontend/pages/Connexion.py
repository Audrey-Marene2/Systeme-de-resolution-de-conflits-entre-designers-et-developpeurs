import streamlit as st
from utils.session_manager import init_session, login_user
from utils import api_client

def main():
    st.title("👤 Connexion utilisateur")
    init_session()

    with st.form("login_form"):
        nom = st.text_input("Nom")
        email = st.text_input("Email")
        role = st.selectbox("Rôle", ["Designer", "Développeur", "Chef de projet"])
        submitted = st.form_submit_button("Se connecter")

        if submitted:
            if nom.strip():
                user = api_client.create_user(nom, email, role)
                if user:
                    login_user(nom, role, user_id=user["id"])
                    st.success(f"Bienvenue {nom} ({role}) !")
                    st.switch_page("pages/Projets.py")
                else:
                    st.error("Échec de création d'utilisateur.")
            else:
                st.warning("Veuillez entrer votre nom avant de continuer.")

if __name__ == "__main__":
    main()

import streamlit as st
import requests
import os
from utils.session_manager import init_session
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()
CORE_URL = os.getenv("CORE_SERVICE_URL")

def main():
    st.title("⚖️ Synthèse et gestion des conflits")
    init_session()

    user = st.session_state.user
    project = st.session_state.project

    if not user or not project:
        st.warning("Veuillez vous connecter et rejoindre un projet.")
        st.stop()

    st.subheader(f"📊 Projet : {project['nom']}")

    # --- Récupération des conflits du projet ---
    try:
        r = requests.get(f"{CORE_URL}/projects/{project['id']}/conflicts")
        if r.status_code == 200:
            conflits = r.json()
        else:
            st.error(f"Erreur {r.status_code} lors du chargement des conflits.")
            conflits = []
    except Exception as e:
        st.error(f"Erreur de connexion au backend : {e}")
        conflits = []

    # --- Affichage des conflits ---
    if conflits:
        st.markdown("## 🔹 Conflits existants")

        for c in conflits:
            auteur_nom = c.get("auteur_nom", "Inconnu")
            statut = c.get("statut", "inconnu").lower()

            with st.expander(f"⚠️ {c['titre']} — _{statut.capitalize()}_"):
                st.markdown(f"**👤 Auteur :** {auteur_nom}")
                st.markdown(f"**📝 Description :** {c['description']}")

                # --- Solutions associées (affichage sans boutons) ---
                try:
                    res = requests.get(f"{CORE_URL}/conflicts/{c['id']}/solutions")
                    solutions = res.json() if res.status_code == 200 else []
                except Exception as e:
                    st.error(f"Erreur lors du chargement des solutions : {e}")
                    solutions = []

                if solutions:
                    st.markdown("### 💡 Solutions proposées")
                    for s in solutions:
                        st.markdown(f"- {s['texte']}")
                        
                else:
                    st.info("Aucune solution proposée pour ce conflit.")

                st.divider()

                # --- Marquer comme résolu ---
                if c["auteur_id"] == user["id"] and statut == "ouvert":
                    if st.button("🟢 Marquer comme résolu", key=f"resolve_{c['id']}"):
                        try:
                            resp = requests.put(
                                f"{CORE_URL}/conflicts/{c['id']}/status",
                                params={"new_status": "résolu", "user_id": user["id"]}
                            )
                            if resp.status_code == 200:
                                st.success("Conflit marqué comme résolu ✅")
                                st.rerun()
                            else:
                                st.error(f"Erreur {resp.status_code} : {resp.text}")
                        except Exception as e:
                            st.error(f"Erreur réseau : {e}")

                # --- Clôturer le conflit ---
                elif user["role"].lower() in ["chef de projet", "manager"] and statut == "ouvert":
                    if st.button("🔒 Clôturer le conflit", key=f"close_{c['id']}"):
                        try:
                            resp = requests.put(
                                f"{CORE_URL}/conflicts/{c['id']}/status",
                                params={"new_status": "clôturé", "user_id": user["id"]}
                            )
                            if resp.status_code == 200:
                                st.success("Conflit clôturé avec succès 🔒")
                                st.rerun()
                            else:
                                st.error(f"Erreur {resp.status_code} : {resp.text}")
                        except Exception as e:
                            st.error(f"Erreur réseau : {e}")
    else:
        st.info("Aucun conflit déclaré pour ce projet.")

if __name__ == "__main__":
    main()


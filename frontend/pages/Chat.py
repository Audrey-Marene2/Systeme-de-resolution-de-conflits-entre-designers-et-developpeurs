import streamlit as st
from utils.session_manager import init_session
from utils import api_client
import time
import os
import requests
from dotenv import load_dotenv

# --- Charger les variables d'environnement ---
load_dotenv()
CORE_URL = os.getenv("CORE_SERVICE_URL")

if not CORE_URL:
    st.error("❌ CORE_SERVICE_URL non défini. Vérifie ton fichier .env dans le dossier frontend.")
    st.stop()


def main():
    st.title("💬 Espace de collaboration du projet")
    init_session()

    user = st.session_state.user
    project = st.session_state.project

    if not user or not project:
        st.warning("Veuillez vous connecter et rejoindre un projet.")
        st.stop()

    st.write(f"Projet actuel : **{project['nom']}**")

    # --- LAYOUT EN 2 COLONNES ---
    col_chat, col_main = st.columns([4, 5], gap="large")

    # ======== COLONNE GAUCHE : CHAT ========
    with col_chat:
        st.subheader("💬 Chat du projet")

        if st.button("🔄 Actualiser le chat"):
            st.rerun()

        # --- Affichage scrollable du chat ---
        chat_html = """
        <div style="height:500px; overflow-y:scroll; padding:10px; border:1px solid #ccc; border-radius:10px;">
        """
        messages = api_client.get_chat_messages(project["id"])
        if messages:
            for m in messages:
                auteur = m.get("user_nom") or "🤖 IA"
                role = m.get("user_role") or "système"

                # Texte
                if m.get("contenu"):
                    chat_html += f"<p><b>{auteur} ({role}) :</b> {m['contenu']}</p>"

                # Image
                if m.get("image_url"):
                    chat_html += f'<img src="{m["image_url"]}" width="300" style="margin-bottom:10px; border-radius:8px;"><br>'
        else:
            chat_html += "<p>Aucun message pour le moment.</p>"

        chat_html += "</div>"
        st.markdown(chat_html, unsafe_allow_html=True)

    # ======== COLONNE DROITE : ACTIONS ========
    with col_main:
        st.subheader("🧠 Espace de collaboration")

        # --- CHOIX DU TYPE D’ACTION ---
        action = st.selectbox(
            "Type d'action",
            [
                "Message général",
                "Déclarer un conflit",
                "Apporter une solution",
                "Laisser un commentaire",
                "Faire appel à l'IA"
            ]
        )

        # --- MESSAGE GÉNÉRAL ---
        if action == "Message général":
            with st.form("send_message"):
                contenu = st.text_area("Votre message")
                image_file = st.file_uploader("Ajouter une image (optionnel)", type=["png", "jpg", "jpeg"])
                submit = st.form_submit_button("Envoyer")

                if submit:
                    if not contenu and not image_file:
                        st.warning("Veuillez saisir un message ou choisir une image.")
                    else:
                        # ✅ Nouvelle version (FormData + fichiers)
                        form_data = {
                            "auteur_id": str(user["id"]),
                            "contenu": contenu or ""
                        }
                        files = {}
                        if image_file:
                            files["image"] = (image_file.name, image_file, image_file.type)

                        try:
                            r = requests.post(
                                f"{CORE_URL}/projects/{project['id']}/messages",
                                data=form_data,
                                files=files
                            )

                            if r.status_code in [200, 201]:
                                st.success("✅ Message envoyé avec succès.")
                                time.sleep(0.5)
                                st.rerun()
                            else:
                                st.error(f"Erreur lors de l’envoi du message ({r.status_code})")

                        except Exception as e:
                            st.error(f"Erreur lors de l’envoi : {e}")

        # --- DÉCLARER UN CONFLIT ---
        elif action == "Déclarer un conflit":
            st.subheader("🧩 Déclarer un nouveau conflit")

            with st.form("add_conflict"):
                titre = st.text_input("Titre du conflit")
                description = st.text_area("Description du conflit")
                submit = st.form_submit_button("🚀 Créer le conflit")

                if submit:
                    if not titre or not description:
                        st.error("Veuillez remplir tous les champs avant de créer le conflit.")
                    else:
                        payload = {
                            "project_id": project["id"],
                            "titre": titre,
                            "description": description,
                            "auteur_id": user["id"]
                        }
                        r = requests.post(f"{CORE_URL}/projects/{project['id']}/conflicts", json=payload)
                        if r.status_code in [200, 201]:
                            st.success("✅ Conflit déclaré avec succès.")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error(f"Erreur lors de la déclaration du conflit. ({r.status_code})")

        # --- APPORTER UNE SOLUTION ---
        elif action == "Apporter une solution":
            st.subheader("💡 Proposer une solution à un conflit existant")

            r = requests.get(f"{CORE_URL}/projects/{project['id']}/conflicts")
            conflits = r.json() if r.status_code == 200 else []
            conflits_ouverts = [c for c in conflits if c.get("statut", "").lower() == "ouvert"]

            if conflits_ouverts:
                conflit_choices = {
                    f"⚠️ {c['description'][:100]}..." if len(c['description']) > 100 else f"⚠️ {c['description']}": c["id"]
                    for c in conflits_ouverts
                }
                conflit_label = st.selectbox(
                    "Sélectionnez un conflit (affichage basé sur la description) :",
                    list(conflit_choices.keys())
                )
                texte = st.text_area("Votre solution proposée")

                if st.button("Soumettre la solution"):
                    conflict_id = conflit_choices[conflit_label]
                    payload = {"texte": texte, "auteur_id": user["id"]}
                    r = requests.post(f"{CORE_URL}/conflicts/{conflict_id}/solutions", json=payload)

                    if r.status_code in [200, 201]:
                        st.success("💡 Solution proposée avec succès.")
                        time.sleep(0.5)
                        st.rerun()
                    else:
                        st.error(f"❌ Erreur lors de l’envoi de la solution ({r.status_code})")
            else:
                st.info("Aucun conflit ouvert disponible pour ce projet.")

        # --- LAISSER UN COMMENTAIRE ---
        elif action == "Laisser un commentaire":
            st.subheader("💬 Ajouter un commentaire à une solution")

            r = requests.get(f"{CORE_URL}/projects/{project['id']}/conflicts")
            conflits = r.json() if r.status_code == 200 else []

            if conflits:
                conflit_choices = {c["titre"]: c["id"] for c in conflits}
                conflit_titre = st.selectbox("Sélectionnez un conflit", list(conflit_choices.keys()))
                conflict_id = conflit_choices[conflit_titre]

                r = requests.get(f"{CORE_URL}/conflicts/{conflict_id}/solutions")
                solutions = r.json() if r.status_code == 200 else []

                if solutions:
                    solution_choices = {f"Solution {s['id']} : {s['texte'][:50]}...": s["id"] for s in solutions}
                    solution_label = st.selectbox("Sélectionnez une solution", list(solution_choices.keys()))
                    comment_text = st.text_area("Votre commentaire")

                    if st.button("Soumettre le commentaire"):
                        solution_id = solution_choices[solution_label]
                        payload = {"texte": comment_text, "auteur_id": user["id"]}
                        r = requests.post(f"{CORE_URL}/solutions/{solution_id}/comments", json=payload)

                        if r.status_code in [200, 201]:
                            st.success("💬 Commentaire ajouté avec succès.")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error(f"❌ Erreur lors de l’ajout du commentaire ({r.status_code})")
                else:
                    st.info("Aucune solution disponible pour ce conflit.")
            else:
                st.info("Aucun conflit disponible pour ce projet.")

        # --- FAIRE APPEL À L'IA ---
        elif action == "Faire appel à l'IA":
            st.subheader("🧠 Faire appel à l’intelligence artificielle")
            st.write("Décrivez un problème ou un conflit et laissez l’IA proposer une analyse ou une solution.")

            description = st.text_area("Décrivez votre problème ou votre conflit")

            if st.button("Analyser avec l'IA"):
                if not description.strip():
                    st.warning("Veuillez entrer une description.")
                else:
                    try:
                        with st.spinner("Analyse en cours..."):
                            res = requests.post(
                                f"{CORE_URL}/ai/analyze_conflict",
                                json={"description": description},
                                timeout=10
                            ).json()

                        st.success("✅ Analyse terminée.")
                        st.markdown("### 💬 Réponse de l’IA :")

                        if res.get("match_found"):
                            st.write(f"**Description détectée :** {res.get('description', '')}")

                            solutions = res.get("solutions", [])
                            if solutions:
                                st.markdown("#### 💡 Suggestions proposées :")
                                for s in solutions:
                                    st.write(f"- {s}")
                            else:
                                st.info("Aucune solution spécifique trouvée.")

                            similars = res.get("similars", [])
                            if similars:
                                st.markdown("#### 🔍 Conflits similaires détectés :")
                                for sim in similars:
                                    st.write(f"**{sim['description']}** — score : {sim['score']}")
                        else:
                            st.warning(res.get("message", "Aucune correspondance trouvée dans la base IA."))

                    except Exception as e:
                        st.error(f"Erreur lors de la communication avec l'IA : {e}")


if __name__ == "__main__":
    main()

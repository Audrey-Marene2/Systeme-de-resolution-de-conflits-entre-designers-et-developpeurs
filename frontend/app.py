import streamlit as st
from utils.session_manager import init_session, logout_user

# 🌈 --- Configuration de la page ---
st.set_page_config(
    page_title="🎨 ArtCollab - Collaboration Designer/Développeur",
    page_icon="🎭",
    layout="wide"
)

# Initialisation de la session utilisateur
init_session()

# --- Barre latérale ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/888/888879.png", width=80)
    st.markdown("## 🎨 **ArtCollab**")
    st.markdown("Une plateforme de collaboration entre **designers** et **développeurs**.")

    st.markdown("---")

    if st.session_state.user:
        st.success(f"👋 Connecté en tant que : **{st.session_state.user['nom']}** ({st.session_state.user['role']})")
        if st.button("🚪 Se déconnecter"):
            logout_user()
            st.experimental_rerun()
    else:
        st.info("🔑 Veuillez d'abord vous connecter (voir la page **Connexion**)")

# --- En-tête principale ---
st.title("🎭 Bienvenue sur ArtCollab")
st.write(
    """
    <div style="font-size: 18px; line-height: 1.6; color: #444;">
        <p>
        Cette plateforme facilite la collaboration entre <b>designers</b> et <b>développeurs</b> 
        dans les projets d’art technologique. 
        Créez, partagez et résolvez des conflits créatifs ensemble !
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# --- Mise en page en colonnes pour dynamiser ---
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div style="background-color:#f0f2f6; padding:20px; border-radius:10px; text-align:center;">
        <h3>🎨 Designers</h3>
        <p>Imaginez, esquissez, proposez vos concepts visuels et artistiques.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div style="background-color:#f0f2f6; padding:20px; border-radius:10px; text-align:center;">
        <h3>💻 Développeurs</h3>
        <p>Transformez les idées en expériences interactives et techniques.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div style="background-color:#f0f2f6; padding:20px; border-radius:10px; text-align:center;">
        <h3>🤝 Collaboration</h3>
        <p>Travaillez ensemble, échangez, et résolvez les conflits créatifs.</p>
    </div>
    """, unsafe_allow_html=True)


st.markdown("---")

# --- Section d’information ou guide ---
st.subheader("💡 Comment ça marche ?")
st.write("""
1. **Créez un projet** ou **rejoignez** un projet existant.  
2. Discutez de vos conflits que vous soyez **designer** ou **développeur** .  
3. Utilisez l’assistant IA trouver des solutions à vos conflits.  
4. Consultez l’historique des discussions à tout moment.
""")

st.markdown("---")

st.caption("🌐 ArtCollab © 2025 — Créé pour favoriser la synergie entre l’art et la technologie.")

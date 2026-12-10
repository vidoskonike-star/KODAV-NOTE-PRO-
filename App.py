import streamlit as st
import pandas as pd
from PIL import Image
import base64
from io import BytesIO
from datetime import date

# --- CONFIGURATION DE LA PAGE ---
st.set_page_config(
    page_title="KODAV NOTE_PRO",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Thème personnalisé Vert & Or
st.markdown("""
<style>
:root {
    --primary-color: #1E6B5B;
    --secondary-color: #D4AF37;
}
.stApp {
    background-color: #F8F9FA;
}
.student-avatar {
    border-radius: 50%;
    object-fit: cover;
    border: 2px solid #D4AF37;
}
</style>
""", unsafe_allow_html=True)

# --- INITIALISATION DE L'ÉTAT DE SESSION ---
if "user_authenticated" not in st.session_state:
    st.session_state.user_authenticated = False
    st.session_state.current_user = None
    st.session_state.active_class = "CE2"
    st.session_state.classes = {
        "CE2": {
            "columns": ["Expression écrite", "Lecture", "Dictée"],
            "students": [
                {
                    "id": 1,
                    "name": "ADJAHO Estelle",
                    "gender": "F",
                    "photo": None,
                    "notes": {"Expression écrite": 20.0, "Lecture": 0.0, "Dictée": 0.0},
                    "behaviors": []
                }
            ],
            "settings": {
                "circonscription": "CS Toviklin",
                "school": "ÉCOLE PRIMAIRE PUBLIQUE TOVIKLIN/ B",
                "year": "2026-2027",
                "term": "1er Trimestre – Évaluation N°1",
                "evaluation": "Évaluation de la 1re étape",
                "scale": "Sur 20",
                "pass_threshold": 50,
                "locality": "Toviklin",
                "date": str(date.today()),
                "teacher": "Kouessi David KOUGBADJI",
                "director": ""
            }
        }
    }

# --- FONCTIONS UTILITAIRES ---
def encode_photo(uploaded_file):
    if uploaded_file is not None:
        image = Image.open(uploaded_file).convert("RGB")
        image.thumbnail((150, 150))
        buffered = BytesIO()
        image.save(buffered, format="JPEG")
        return base64.b64encode(buffered.getvalue()).decode()
    return None

def calculate_stats(students, columns):
    boys = [s for s in students if s.get("gender") == "M"]
    girls = [s for s in students if s.get("gender") == "F"]
    return {
        "total": len(students),
        "boys": len(boys),
        "girls": len(girls)
    }

# --- FENÊTRES MODALES (ACTIONS RAPIDES "+") ---
@st.dialog("Nouvelle colonne (Matière)")
def add_column_dialog():
    col_name = st.text_input("Nom de la matière / colonne", placeholder="Ex: Mathématiques")
    if st.button("Ajouter la colonne", type="primary"):
        if col_name:
            class_data = st.session_state.classes[st.session_state.active_class]
            if col_name not in class_data["columns"]:
                class_data["columns"].append(col_name)
                for s in class_data["students"]:
                    s["notes"][col_name] = 0.0
                st.rerun()
            else:
                st.warning("Cette colonne existe déjà.")

@st.dialog("Nouvel élève")
def add_student_dialog():
    name = st.text_input("Nom et Prénoms", placeholder="Ex: MENSAH Jean")
    gender = st.selectbox("Sexe", ["F", "M"])
    photo_file = st.file_uploader("Photo de l'élève", type=["jpg", "jpeg", "png"])
    if st.button("Enregistrer l'élève", type="primary"):
        if name:
            class_data = st.session_state.classes[st.session_state.active_class]
            new_id = max([s["id"] for s in class_data["students"]], default=0) + 1
            notes_init = {col: 0.0 for col in class_data["columns"]}
            class_data["students"].append({
                "id": new_id,
                "name": name,
                "gender": gender,
                "photo": encode_photo(photo_file),
                "notes": notes_init,
                "behaviors": []
            })
            st.rerun()

@st.dialog("Ajouter un comportement")
def add_behavior_dialog():
    class_data = st.session_state.classes[st.session_state.active_class]
    if not class_data["students"]:
        st.info("Aucun élève dans cette classe.")
        return
    student_names = {s["name"]: s for s in class_data["students"]}
    selected_name = st.selectbox("Élève", list(student_names.keys()))
    b_type = st.selectbox("Type", ["Présent", "Absent", "Retard", "Félicitations", "Avertissement"])
    note = st.text_input("Observation (optionnel)")
    if st.button("Valider", type="primary"):
        student_names[selected_name]["behaviors"].append({
            "date": str(date.today()),
            "type": b_type,
            "note": note
        })
        st.rerun()

# --- SYSTÈME D'AUTHENTIFICATION ---
def auth_view():
    st.title("Connexion - KODAV NOTE_PRO")
    tab1, tab2 = st.tabs(["Connexion", "Inscription"])
    with tab1:
        username = st.text_input("Identifiant", value="Kouessi David KOUGBADJI")
        password = st.text_input("Mot de passe", type="password")
        if st.button("Se connecter", type="primary"):
            if username and password:
                st.session_state.user_authenticated = True
                st.session_state.current_user = username
                st.rerun()
            else:
                st.error("Veuillez remplir tous les champs.")
    with tab2:
        new_user = st.text_input("Nouvel identifiant")
        new_pass = st.text_input("Nouveau mot de passe", type="password")
        if st.button("S'inscrire"):
            if new_user and new_pass:
                st.success("Compte créé. Vous pouvez vous connecter.")

if not st.session_state.user_authenticated:
    auth_view()
    st.stop()

# --- EN-TÊTE PRINCIPAL ---
current_class = st.session_state.classes[st.session_state.active_class]
cfg = current_class["settings"]

st.title("Carnet de l'enseignant")
st.caption(f"{cfg['school']} — Année {cfg['year']}")

# Barre d'actions rapides (Équivalent du bouton "+")
act1, act2, act3, act4 = st.columns([2, 2, 2, 2])
with act1:
    st.session_state.active_class = st.selectbox("Classe", list(st.session_state.classes.keys()), label_visibility="collapsed")
with act2:
    if st.button("➕ Nouvelle colonne", use_container_width=True):
        add_column_dialog()
with act3:
    if st.button("👤 Nouvel étudiant", use_container_width=True):
        add_student_dialog()
with act4:
    if st.button("⚡ Comportement", use_container_width=True):
        add_behavior_dialog()

# --- NAVIGATION DES ONGLETS ---
tab_notes, tab_synthese, tab_config = st.tabs(["Saisie des notes", "Synthèse", "Configuration"])

# --- ONGLET 1 : SAISIE DES NOTES & PROFILS ---
with tab_notes:
    students = current_class["students"]
    columns = current_class["columns"]

    for index, student in enumerate(students):
        with st.container(border=True):
            cols = st.columns([0.5, 1, 2.5] + [1.5] * len(columns) + [1.5])
            
            # Numéro
            cols[0].markdown(f"**{index + 1}**")
            
            # Photo de l'élève
            if student["photo"]:
                cols[1].markdown(
                    f'<img src="data:image/jpeg;base64,{student["photo"]}" width="55" height="55" class="student-avatar">',
                    unsafe_allow_html=True
                )
            else:
                cols[1].markdown("🧑‍🎓")

            # Nom et comportements récents
            b_summary = ", ".join([b["type"] for b in student["behaviors"][-2:]]) if student["behaviors"] else "Aucun"
            cols[2].markdown(f"**{student['name']}** ({student['gender']})\n\n*Suivi : {b_summary}*")

            # Saisie des notes par colonne dynamique
            max_val = 20.0 if cfg["scale"] == "Sur 20" else (10.0 if cfg["scale"] == "Sur 10" else 100.0)
            for i, col_name in enumerate(columns):
                current_val = float(student["notes"].get(col_name, 0.0))
                student["notes"][col_name] = cols[3 + i].number_input(
                    col_name,
                    min_value=0.0,
                    max_value=max_val,
                    value=min(current_val, max_val),
                    step=0.5,
                    key=f"note_{student['id']}_{col_name}"
                )

            # Modification rapide de la photo
            new_photo = cols[-1].file_uploader("📷", type=["jpg", "png"], key=f"upd_photo_{student['id']}", label_visibility="collapsed")
            if new_photo:
                student["photo"] = encode_photo(new_photo)
                st.rerun()

# --- ONGLET 2 : SYNTHÈSE & ANALYSES ---
with tab_synthese:
    st.header("Statistiques et Synthèse")
    stats = calculate_stats(current_class["students"], current_class["columns"])
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Élèves", stats["total"])
    m2.metric("Garçons", stats["boys"])
    m3.metric("Filles", stats["girls"])

    if current_class["students"]:
        rows = []
        for s in current_class["students"]:
            row = {"Élève": s["name"], "Sexe": s["gender"]}
            row.update(s["notes"])
            notes_vals = list(s["notes"].values())
            row["Moyenne"] = round(sum(notes_vals) / len(notes_vals), 2) if notes_vals else 0.0
            row["Comportements"] = len(s["behaviors"])
            rows.append(row)
        st.dataframe(pd.DataFrame(rows), use_container_width=True)

# --- ONGLET 3 : CONFIGURATION ACADÉMIQUE ---
with tab_config:
    st.header("Configuration académique")
    
    c1, c2 = st.columns(2)
    with c1:
        cfg["circonscription"] = st.text_input("Circonscription scolaire", cfg["circonscription"])
        cfg["school"] = st.text_input("Nom de l'établissement", cfg["school"])
        cfg["year"] = st.text_input("Année scolaire", cfg["year"])
        cfg["term"] = st.text_input("Trimestre / Période", cfg["term"])
        cfg["evaluation"] = st.text_input("Titre de l'évaluation", cfg["evaluation"])
    with c2:
        cfg["scale"] = st.selectbox("Échelle de moyenne générale", ["Sur 20", "Sur 10", "Sur 100"], index=["Sur 20", "Sur 10", "Sur 100"].index(cfg["scale"]))
        cfg["pass_threshold"] = st.number_input("Seuil de réussite (%)", min_value=0, max_value=100, value=cfg["pass_threshold"])
        cfg["locality"] = st.text_input("Localité (« Fait à... »)", cfg["locality"])
        cfg["date"] = st.date_input("Date officielle", date.fromisoformat(cfg["date"])).isoformat()
        cfg["director"] = st.text_input("Directeur - Nom et Prénoms", cfg["director"])
        cfg["teacher"] = st.text_input("Titulaire - Nom et Prénoms", cfg["teacher"])

    if st.button("Enregistrer la configuration", type="primary"):
        st.success("Configuration enregistrée avec succès.")

    st.subheader("Aperçu de l'en-tête du bilan")
    st.markdown(f"""
    <div style="border: 2px solid #D4AF37; padding: 20px; border-radius: 8px; background-color: white;">
        <p style="margin:0; color:#1E6B5B; font-weight:bold;">{cfg['circonscription']}</p>
        <h2 style="text-align: center; color: #1E6B5B; margin-top:5px;">{cfg['school']}</h2>
        <h4 style="text-align: center;">{cfg['term']} — {cfg['evaluation']}</h4>
        <p><b>Titulaire :</b> {cfg['teacher']} | <b>Directeur :</b> {cfg['director'] or 'Non renseigné'}</p>
        <p style="text-align: right;">Fait à {cfg['locality']}, le {cfg['date']}</p>
    </div>
    """, unsafe_allow_html=True)

import streamlit as st
import pandas as pd
import datetime
import random
import os
from cryptography.fernet import Fernet
from sklearn.ensemble import IsolationForest
import matplotlib.pyplot as plt
import seaborn as sns

# =========================
# 1. Configuración y cifrado
# =========================
key = Fernet.generate_key()
cipher = Fernet(key)

def encrypt_data(text):
    return cipher.encrypt(text.encode()).decode()

def decrypt_data(token):
    return cipher.decrypt(token.encode()).decode()

# =========================
# 2. Base de datos simulada
# =========================
if 'patients' not in st.session_state:
    st.session_state.patients = pd.DataFrame([
        {"id":1, "nombre":"Paciente A", "edad":30, "historial":"Diabetes"},
        {"id":2, "nombre":"Paciente B", "edad":45, "historial":"Hipertensión"},
        {"id":3, "nombre":"Paciente C", "edad":60, "historial":"Asma"},
        {"id":4, "nombre":"Paciente D", "edad":50, "historial":"Cardiopatía"},
    ])
    st.session_state.patients['historial_enc'] = st.session_state.patients['historial'].apply(encrypt_data)

# =========================
# 3. Usuarios simulados con roles
# =========================
users = {
    "admin": {"password":"admin123", "role":"administrador"},
    "medico": {"password":"medico123", "role":"medico"},
    "enfermero": {"password":"enfer123", "role":"enfermero"}
}

# =========================
# 4. Logs, alertas y DLP
# =========================
if 'logs' not in st.session_state:
    st.session_state.logs = pd.DataFrame(columns=["usuario","accion","timestamp"])
if 'alerts' not in st.session_state:
    st.session_state.alerts = pd.DataFrame(columns=["usuario","accion","nivel","timestamp"])
if 'dlp_logs' not in st.session_state:
    st.session_state.dlp_logs = pd.DataFrame(columns=["usuario","accion","detected","timestamp"])

def log_action(usuario, accion):
    new_log = pd.DataFrame([{
        "usuario":usuario,
        "accion":accion,
        "timestamp":datetime.datetime.now()
    }])
    st.session_state.logs = pd.concat([st.session_state.logs, new_log], ignore_index=True)

def dlp_check(usuario, accion):
    detected = "Sí" if random.random() < 0.2 else "No"
    new_dlp = pd.DataFrame([{
        "usuario":usuario,
        "accion":accion,
        "detected":detected,
        "timestamp":datetime.datetime.now()
    }])
    st.session_state.dlp_logs = pd.concat([st.session_state.dlp_logs, new_dlp], ignore_index=True)
    return detected=="Sí"

# =========================
# 5. MFA simulado
# =========================
def generate_mfa_code(username):
    if 'mfa_codes' not in st.session_state:
        st.session_state.mfa_codes = {}
    if username not in st.session_state.mfa_codes:
        st.session_state.mfa_codes[username] = str(random.randint(100000, 999999))
    return st.session_state.mfa_codes[username]

# =========================
# 6. IA ligera y alertas
# =========================
def detect_anomalies():
    logs_df = st.session_state.logs
    alerts_list = []
    if len(logs_df) < 3:
        return st.session_state.alerts
    model = IsolationForest(contamination=0.2, random_state=42)
    logs_numeric = pd.DataFrame([i for i in range(len(logs_df))], columns=["index"])
    model.fit(logs_numeric)
    preds = model.predict(logs_numeric)
    suspicious = logs_df[preds==-1]
    for idx, row in suspicious.iterrows():
        nivel = random.choice(["Bajo", "Medio", "Alto"])
        alerts_list.append({
            "usuario":row['usuario'],
            "accion":row['accion'],
            "nivel":nivel,
            "timestamp":row['timestamp']
        })
    if alerts_list:
        st.session_state.alerts = pd.DataFrame(alerts_list)
    return st.session_state.alerts

# =========================
# 7. Dashboard Streamlit avanzado
# =========================
st.set_page_config(page_title="MVP Ciberseguridad Médica Avanzado", layout="wide")
st.title("MVP Simulado de Ciberseguridad Médica (Versión Avanzada)")

# Contenido inicial visible
st.write("¡Bienvenido! Ingrese sus credenciales en la barra lateral para acceder al dashboard completo.")
st.subheader("Pacientes (vista de prueba)")
st.dataframe(st.session_state.patients[['id','nombre','edad']])

# --- Login en sidebar ---
st.sidebar.header("Login")
username = st.sidebar.text_input("Usuario")
password = st.sidebar.text_input("Contraseña", type="password")

logged_in = False
role = None

if username and password:
    if username in users and users[username]["password"]==password:
        mfa_code = generate_mfa_code(username)
        user_mfa = st.sidebar.text_input("Ingrese código MFA")
        st.sidebar.info(f"Tu código MFA (simulado): {mfa_code}")
        if user_mfa == mfa_code:
            logged_in = True
            role = users[username]['role']
            st.success(f"Bienvenido {username} ({role})")
        elif user_mfa:
            st.sidebar.error("Código MFA incorrecto")
    else:
        st.sidebar.error("Usuario o contraseña incorrectos")

# --- Dashboard solo si logueado ---
if logged_in:
    st.subheader("Pacientes (datos simulados)")
    for idx,row in st.session_state.patients.iterrows():
        st.write(f"ID: {row['id']}, Nombre: {row['nombre']}, Edad: {row['edad']}, Historial: {decrypt_data(row['historial_enc'])}")
        if st.button(f"Acceder historial {row['nombre']}", key=row['id']):
            log_action(username, f"Accedió historial de {row['nombre']}")
            if dlp_check(username, f"Accedió historial de {row['nombre']}"):
                st.warning(f"¡Prevención DLP activada! Acceso potencialmente riesgoso.")
            else:
                st.info(f"Historial de {row['nombre']} accesado.")

    if role == "administrador":
        st.subheader("Logs de acciones")
        st.dataframe(st.session_state.logs)

    st.subheader("Alertas de seguridad (IA ligera)")
    detected_alerts = detect_anomalies()
    if detected_alerts.empty:
        st.write("No se detectaron accesos sospechosos.")
    else:
        def color_nivel(nivel):
            if nivel=="Alto": return 'background-color: #ff4d4d'
            elif nivel=="Medio": return 'background-color: #ffcc00'
            else: return 'background-color: #99ff99'
        st.dataframe(detected_alerts.style.applymap(color_nivel, subset=['nivel']))
        st.warning("¡Alertas generadas por la IA!")

    st.subheader("Visualización de eventos y alertas")
    if not st.session_state.logs.empty:
        plt.figure(figsize=(8,4))
        sns.countplot(x='usuario', data=st.session_state.logs)
        plt.title("Cantidad de acciones por usuario")
        st.pyplot(plt)

    if not st.session_state.alerts.empty:
        plt.figure(figsize=(8,4))
        sns.countplot(x='nivel', data=st.session_state.alerts)
        plt.title("Cantidad de alertas por nivel de riesgo")
        st.pyplot(plt)

    if not st.session_state.dlp_logs.empty:
        plt.figure(figsize=(8,4))
        sns.countplot(x='detected', data=st.session_state.dlp_logs)
        plt.title("Eventos detectados por DLP")
        st.pyplot(plt)

    st.subheader("Simulación de intentos de acceso indebido")
    if st.button("Generar intento de ataque simulado"):
        atacante = random.choice(list(users.keys()))
        accion = "Intento de acceso indebido a datos críticos"
        log_action(atacante, accion)
        dlp_check(atacante, accion)
        st.warning(f"¡Intento de acceso indebido registrado! Usuario: {atacante}")

    st.subheader("Backup y recuperación simulada")
    backup_file = "backup_patients.csv"
    if st.button("Realizar backup"):
        st.session_state.patients.to_csv(backup_file, index=False)
        st.success(f"Backup realizado con éxito ({backup_file})")
    if st.button("Restaurar backup"):
        if os.path.exists(backup_file):
            st.session_state.patients = pd.read_csv(backup_file)
            st.session_state.patients['historial_enc'] = st.session_state.patients['historial'].apply(encrypt_data)
            st.success("Backup restaurado con éxito.")
        else:
            st.error("No se encontró archivo de backup.")

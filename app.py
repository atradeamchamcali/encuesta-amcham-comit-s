import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

# --- CONFIGURACIÓN VISUAL ---
st.set_page_config(page_title="Encuesta AmCham", page_icon="📝", layout="centered")

st.title("Encuesta - Comités Empresariales")
st.markdown("El objetivo es estructurar agendas alineadas con las necesidades reales de las empresas de la región.")

# --- CONEXIÓN A GOOGLE SHEETS ---
# Fíjate que aquí YA NO hay ninguna línea que diga "st.secrets = ..."
# Esta parte leerá automáticamente el archivo que creaste con reparar.py
try:
    conn = st.connection("gsheets", type=GSheetsConnection)
except Exception as e:
    st.error("⚠️ Error de conexión. Asegúrate de haber ejecutado 'py reparar.py' primero.")
    st.stop()

# --- BASE DE DATOS DE COMITÉS ---
comites_data = {
    "Gestión de Riesgos": {
        "enfoque": "Continuidad del negocio, sanciones, crisis y pérdidas económicas.",
        "temas": ["Ciberseguridad y gestión del riesgo digital", "SAGRILAFT, PTEE y debida diligencia", "Compliance corporativo y responsabilidad de administradores", "Fraude corporativo y control interno", "Gestión de crisis empresariales y riesgo reputacional.", "Planes de continuidad del negocio (BCP)", "Protección de datos personales y seguridad de la información"]
    },
    "Tributario": {
        "enfoque": "Análisis normativo, riesgos fiscales, sanciones y planeación.",
        "temas": ["Cambios tributarios vigentes y escenarios para 2026", "Planeación tributaria responsable y gestión de riesgos fiscales", "Fiscalización y controversias con la DIAN: cómo prepararse", "Implicaciones tributarias para operaciones internacionales", "Tendencias en tributación empresarial y cumplimiento"]
    },
    "Laboral y Relaciones Humanas": {
        "enfoque": "Normatividad laboral, clima organizacional y relaciones sindicales.",
        "temas": ["Cambios recientes en legislación laboral y su impacto empresarial", "Fiscalización del Ministerio de Trabajo", "Relaciones sindicales: prevención de conflictos y negociación efectiva", "Retos en contratación, desvinculación y outsourcing", "Acoso laboral y sexual: obligaciones y prevención", "Manejo de conflictos laborales y crisis internas", "Salud mental, ausentismo y riesgos psicosociales"]
    },
    "NIIF": {
        "enfoque": "Aplicación práctica de IFRS.",
        "temas": ["Cambios recientes en NIIF y su aplicación práctica", "Impacto financiero de cambios normativos recientes", "Errores comunes en la implementación y cómo evitarlos", "Preparación para auditorías bajo estándares internacionales", "Riesgos financieros reflejados en los estados financieros"]
    },
    "Comercio Exterior": {
        "enfoque": "Facilitación del comercio, aduanas, competitividad y logística.",
        "temas": ["Cambios recientes en la normativa aduanera y su impacto operativo en 2026", "Gestión de riesgos y contingencias en procesos de importación y exportación", "Retos logísticos y costos del comercio internacional en el contexto regional", "Relación empresa-DIAN: buenas prácticas y errores frecuentes", "Tendencias en comercio con EE.UU. y oportunidades para empresas del suroccidente"]
    },
    "Sostenibilidad": {
        "enfoque": "Desempeño económico, ambiental, social y reputacional.",
        "temas": ["Green contracting y finanzas sostenibles", "Integración de la sostenibilidad en la estrategia corporativa", "Sostenibilidad y competitividad empresarial en mercados internacionales", "Reportes de sostenibilidad y riesgos reputacionales", "Cambio climático y continuidad del negocio"]
    },
    "Propiedad Intelectual": {
        "enfoque": "Activos intangibles e innovación.",
        "temas": ["Protección de marcas, patentes y secretos empresariales", "Gestión estratégica de la propiedad intelectual en las empresas", "Riesgos por uso indebido de activos intangibles", "PI y competitividad en mercados internacionales", "Casos prácticos de litigios y prevención en propiedad intelectual"]
    },
    "Asuntos Corporativos": {
        "enfoque": "Direccionamiento ejecutivo y crecimiento organizacional.",
        "temas": ["Gobierno corporativo y toma de decisiones estratégicas", "Rol de juntas directivas en la gestión de riesgos y crecimiento", "Estrategias de crecimiento empresarial en contextos inciertos", "Gestión de crisis desde la alta dirección", "Tendencias en liderazgo y direccionamiento corporativo"]
    }
}

# --- INTERFAZ ---
st.header("Información General")
col1, col2 = st.columns(2)
with col1:
    empresa = st.text_input("1. Empresa *")
    cargo = st.text_input("3. Cargo *")
with col2:
    nombre = st.text_input("2. Nombre completo *")

st.divider()

st.header("Comités")
st.write("Seleccione los comités de su interés:")
comites_seleccionados = st.multiselect("Opciones disponibles:", options=list(comites_data.keys()))

respuestas_temas = {}

if comites_seleccionados:
    for comite in comites_seleccionados:
        st.markdown("---")
        st.subheader(f"📍 {comite}")
        st.caption(f"Enfoque: {comites_data[comite]['enfoque']}")
        
        temas = st.multiselect(
            f"Cuáles de los siguientes temas le gustaría que se trataran en el Comité de {comite}?", 
            options=comites_data[comite]["temas"], 
            key=f"t_{comite}"
        )
        otro = st.text_input(f"Otro tema (opcional):", key=f"o_{comite}")
        
        final = temas + ([otro] if otro else [])
        respuestas_temas[comite] = "; ".join(final)

st.divider()
comentario = st.text_area("Comentarios adicionales:")

# --- ENVÍO ---
if st.button("Enviar Encuesta", type="primary"):
    if not empresa or not nombre or not cargo or not comites_seleccionados:
        st.error("⚠️ Por favor complete todos los datos obligatorios.")
    else:
        # 1. ORDEN EXACTO SEGÚN TU HOJA DE CÁLCULO
        columnas_ordenadas = [
            "Empresa", 
            "Nombre", 
            "Cargo", 
            "Tributario", 
            "Laboral y Relaciones Humanas", 
            "NIIF", 
            "Comercio Exterior", 
            "Sostenibilidad", 
            "Propiedad Intelectual", 
            "Asuntos Corporativos", 
            "Comentario", 
            "Gestión de Riesgos"
        ]
        
        # 2. Mapeo de datos actuales
        datos = {
            "Empresa": empresa, 
            "Nombre": nombre, 
            "Cargo": cargo, 
            "Comentario": comentario
        }
        
        # 3. Llenar los comités (asegurando que todos existan en el diccionario)
        for c in comites_data:
            datos[c] = respuestas_temas.get(c, "")
        
        # 4. Crear DataFrame y FORZAR el orden de las columnas
        df_nuevo = pd.DataFrame([datos])
        df_nuevo = df_nuevo.reindex(columns=columnas_ordenadas, fill_value="")
        
        try:
            URL_HOJA = "https://docs.google.com/spreadsheets/d/12_vLZHpgGmPJ5tXWvxjMQdY4CjLaxQONaLuREBgHAz8/edit"
            
            # Leer datos actuales y asegurar que también sigan el orden
            df_actual = conn.read(spreadsheet=URL_HOJA, ttl=0)
            df_actual = df_actual.reindex(columns=columnas_ordenadas, fill_value="")
            
            # Concatenar
            df_final = pd.concat([df_actual, df_nuevo], ignore_index=True)
            
            # Actualizar Google Sheets
            conn.update(data=df_final, spreadsheet=URL_HOJA)
            
            st.success("✅ ¡Encuesta guardada correctamente en el orden deseado!")
            st.balloons()
            
        except Exception as e:
            st.error(f"❌ Error de sincronización: {e}")
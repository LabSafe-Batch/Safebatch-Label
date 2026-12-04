import streamlit as st
from google import genai
from PIL import Image

# 1. Configuración visual de la página
st.set_page_config(page_title="SafeBatch Label™ | Auditoría RSA", page_icon="🏷️", layout="wide")

# Control de cuota por sesión para proteger la API Key gratuita
MAX_AUDITORIAS_SESION = 3
if "conteo_auditorias" not in st.session_state:
    st.session_state.conteo_auditorias = 0

st.title("🏷️ SafeBatch Label™")
st.subheader("Auditoría Integral de Rotulado Nutricional (RSA DS 977/96 & Ley 20.606)")
st.markdown("Sube las fotos o artes finales de **todas las caras del envase** (frontal, posterior, laterales) para realizar un escaneo normativo completo antes de imprimir.")

# 2. Barra lateral: Datos físicos del envase y ecosistema
with st.sidebar:
    st.header("📐 Datos del Envase")
    tipo_alimento = st.selectbox("Naturaleza del alimento", ["Sólido (g)", "Líquido (ml)"])
    
    st.markdown("**Cara Principal (Frontal)**")
    ancho_cm = st.number_input("Ancho cara principal (cm)", min_value=1.0, value=9.5, step=0.5)
    alto_cm = st.number_input("Alto del envase (cm)", min_value=1.0, value=17.5, step=0.5)
    area_cm2 = round(ancho_cm * alto_cm, 2)
    st.info(f"Superficie cara principal: **{area_cm2} cm²**")
    
    tiene_laterales = st.checkbox("¿Envase con caras laterales? (ej. Tetra Pak, caja)", value=True)
    if tiene_laterales:
        ancho_lateral_cm = st.number_input("Ancho / Profundidad lateral (cm)", min_value=1.0, value=6.0, step=0.5)
        area_lateral_cm2 = round(ancho_lateral_cm * alto_cm, 2)
        st.info(f"Superficie cara lateral: **{area_lateral_cm2} cm²**")
        info_lateral_prompt = f"- Dimensiones cara lateral: {ancho_lateral_cm} cm x {alto_cm} cm (Área lateral: {area_lateral_cm2} cm², donde suele ubicarse tabla nutricional, ingredientes y alérgenos)."
    else:
        info_lateral_prompt = "- Envase sin caras laterales diferenciadas (formato plano/cilíndrico)."

    st.caption("💡 Tip: Sube todas las caras visibles del producto (frente, tabla nutricional, ingredientes y base/lote) para una auditoría sin vacíos.")
    
    st.divider()
    restantes = max(0, MAX_AUDITORIAS_SESION - st.session_state.conteo_auditorias)
    st.caption(f"🛡️ Auditorías disponibles en esta sesión: **{restantes} de {MAX_AUDITORIAS_SESION}**")
    st.markdown("Parte del ecosistema **SafeBatch™** — Tecnología aplicada a Inocuidad Alimentaria y Cumplimiento Regulatorio.")

# 3. Área principal: Carga multicara y ejecución
col1, col2 = st.columns([1, 1.3])

with col1:
    st.markdown("### 1. Carga todas las caras del producto")
    archivos_subidos = st.file_uploader(
        "Selecciona todas las imágenes del envase (JPG, JPEG, PNG)",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True
    )
    
    imagenes = []
    if archivos_subidos:
        st.success(f"📸 {len(archivos_subidos)} cara(s) cargada(s) para escaneo integral.")
        cols_preview = st.columns(2)
        for idx, archivo in enumerate(archivos_subidos):
            img = Image.open(archivo)
            imagenes.append(img)
            with cols_preview[idx % 2]:
                st.image(img, caption=f"Cara {idx + 1}: {archivo.name}", use_container_width=True)

with col2:
    st.markdown("### 2. Informe de Auditoría Regulatoria")
    
    if st.button("🔍 Auditar Envase Completo", type="primary", use_container_width=True):
        if st.session_state.conteo_auditorias >= MAX_AUDITORIAS_SESION:
            st.warning("⚠️ Has alcanzado el límite de 3 auditorías gratuitas de demostración en esta sesión. Recarga la página si necesitas iniciar una nueva sesión o contáctanos para uso corporativo.")
        elif "GEMINI_API_KEY" not in st.secrets:
            st.error("⚠️ Falta configurar GEMINI_API_KEY en los Secrets de Streamlit Cloud.")
        elif not imagenes:
            st.warning("⚠️ Primero debes subir las imágenes de las caras del envase.")
        else:
            with st.spinner(f"Escaneando y cruzando información de {len(imagenes)} cara(s) según RSA DS 977/96 y Ley 20.606..."):
                try:
                    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
                    
                    prompt_auditoria = f"""
                    Eres el motor de análisis regulatorio del sistema SafeBatch Label™ para la revisión preventiva de rotulado de alimentos en Chile bajo el Reglamento Sanitario de los Alimentos (DS N° 977/96) y la Ley N° 20.606.
                    
                    ESTILO Y TONO OBLIGATORIOS:
                    - Redacta en tercera persona / tono técnico neutro e impersonal.
                    - NUNCA te atribuyas títulos profesionales ni hables en primera persona (prohibido escribir frases como "Como Ingeniero en Alimentos...", "Como experto..." o "Presento el informe...").
                    - Comienza directamente con el encabezado: "### 📋 Informe Técnico de Revisión de Rotulación — SafeBatch Label™" seguido de la identificación breve del producto detectado y las caras analizadas.
                    
                    El usuario ha subido {len(imagenes)} imagen(es) correspondientes a las distintas caras de UN MISMO envase (frontal, posterior y/o laterales). Consolida y cruza toda la información visible entre todas las caras antes de emitir cada juicio.
                    
                    Parámetros físicos del envase:
                    - Naturaleza del alimento: {tipo_alimento}
                    - Dimensiones cara principal (frontal): {ancho_cm} cm x {alto_cm} cm (Área cara principal: {area_cm2} cm²).
                    {info_lateral_prompt}
                    
                    REGLAS TÉCNICAS Y NORMATIVAS OBLIGATORIAS:
                    1. **Cruce Multicara (Frontal + Laterales + Posterior):** No evalúes cada foto por separado; integra los datos de todas las caras (ej. cruza los ingredientes y tabla nutricional ubicados en los laterales con los sellos "ALTO EN" y claims de la cara frontal). Si algún dato obligatorio del Art. 107 o 115 no aparece en ninguna de las imágenes subidas, repórtalo como faltante indicando que debe verificarse si está en otra cara no fotografiada.
                    2. **Lote y Fechas en Artes Pre-Imprenta:** En artes de imprenta el lote y las fechas de elaboración/vencimiento se imprimen en línea (inkjet/láser). No exijas la fecha definitiva impresa; verifica si existe la leyenda de referencia (ej. "Ver envase / tapa / borde / parte superior") o una zona reservada para fechador.
                    3. **Alérgenos en la Denominación (Art. 107 h):** Si la propia denominación del producto ya identifica de forma inequívoca el alérgeno (por ejemplo, "Leche", "Huevo", "Maní", "Nuez"), el RSA exime de repetir la frase "Contiene..." o destacar nuevamente ese mismo ingrediente como alérgeno oculto; márcalo como ✅ CUMPLE indicando esta exención normativa.
                    4. **Altura mínima del Contenido Neto (NCh 1650 / Art. 107 b):** Usa los rangos oficiales según el área de la cara principal ({area_cm2} cm²): <=32 cm²: 1,5 mm | >32 a 161 cm²: 2 mm | >161 a 645 cm²: 3 mm | >645 a 2580 cm²: 4,5 mm.
                    5. **Sellos Oficiales (Art. 120 bis DS 977/96):** Los sellos en Chile son exclusivamente OCTÓGONOS negros con borde blanco (NUNCA rombos) y las únicas 4 leyendas legales son: "ALTO EN CALORÍAS", "ALTO EN GRASAS SATURADAS", "ALTO EN AZÚCARES" y "ALTO EN SODIO". Jamás uses "Alto en energía". El cálculo de superficie para exención (< 30 cm²) y tamaño mínimo del octógono se rige exclusivamente por el área de la **cara principal ({area_cm2} cm²)**.
                    6. **Regla de Adición (Art. 120 bis):** Un alimento SOLO lleva sellos "ALTO EN" si en sus ingredientes se le han adicionado sodio, azúcares, miel, jarabes o grasas saturadas (o ingredientes que los contengan). Si es un alimento sin adición de nutrientes críticos (ej. leche fluida natural sin azúcares ni sodio añadidos), NO lleva sellos aunque supere los límites por 100 g/ml.
                    
                    Entrega el informe estructurado en Markdown con semáforo (✅ CUMPLE / ⚠️ OBSERVACIÓN / 🚨 HALLAZGO CRÍTICO):
                    
                    1. **Denominación del alimento y Contenido Neto (Art. 107 a, b)**
                    2. **Lista de Ingredientes y Aditivos (Art. 107 e)**
                    3. **Declaración de Alérgenos (Art. 107 h)**
                    4. **Trazabilidad, Espacio de Fechador, Origen y Resolución Sanitaria (Art. 107 c, d, f, g, i)**
                    5. **Tabla Nutricional (Art. 115)**
                    6. **Sellos "ALTO EN" (Art. 120 bis DS 977/96 - Etapa 3)**
                    7. **Descriptores Nutricionales y Legibilidad (Art. 106 y 120)**
                    
                    Finaliza con un **Resumen Ejecutivo para el Diseñador / Imprenta** con acciones concretas antes de aprobar la prueba de color y un **Dictamen Preliminar**.
                    """
                    
                    modelos_activos = [
                        m.name.replace("models/", "")
                        for m in client.models.list()
                        if "generateContent" in (m.supported_actions or [])
                        and "flash" in m.name.lower()
                        and "embedding" not in m.name.lower()
                    ]
                    modelos_activos.sort(key=lambda x: 0 if "3.8-flash" in x else 1)
                    
                    respuesta = None
                    for modelo in modelos_activos:
                        try:
                            respuesta = client.models.generate_content(
                                model=modelo,
                                contents=[*imagenes, prompt_auditoria]
                            )
                            break
                        except Exception as err:
                            if "503" in str(err) or "UNAVAILABLE" in str(err) or "404" in str(err) or "429" in str(err):
                                continue
                            raise err
                    
                    if respuesta is not None:
                        st.session_state.conteo_auditorias += 1
                        st.success("¡Auditoría integral completada!")
                        st.markdown(respuesta.text)
                    else:
                        st.warning("⚠️ Los servidores de IA tienen alta demanda en este momento. Espera 15 segundos y vuelve a presionar el botón.")
                        
                except Exception as e:
                    st.error(f"Ocurrió un error al analizar las imágenes: {e}")

# 4. Pie de página con Disclaimer Técnico y Legal
st.divider()
st.caption(
    "**Aviso Legal (Disclaimer):** SafeBatch Label™ es una herramienta tecnológica de apoyo preventivo para la revisión pre-imprenta de rotulado nutricional según el Reglamento Sanitario de los Alimentos (DS N° 977/96) y la Ley N° 20.606 de Chile. "
    "Los resultados generados mediante inteligencia artificial tienen carácter orientativo y no constituyen certificación oficial ni reemplazan la validación técnica final de un profesional especialista ni las atribuciones de fiscalización de la SEREMI de Salud. "
    "Las imágenes cargadas se procesan únicamente para generar el informe en pantalla y no se almacenan de forma permanente."
)

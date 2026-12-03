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
    ancho_cm = st.number_input("Ancho cara principal (cm)", min_value=1.0, value=10.0, step=0.5)
    alto_cm = st.number_input("Alto cara principal (cm)", min_value=1.0, value=15.0, step=0.5)
    area_cm2 = round(ancho_cm * alto_cm, 2)
    st.info(f"Superficie cara principal: **{area_cm2} cm²**")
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
                    Actúa como un Ingeniero en Alimentos experto en regulación sanitaria chilena (Reglamento Sanitario de los Alimentos DS 977/96 y Ley 20.606 sobre composición nutricional y sellos "ALTO EN").
                    
                    El usuario ha subido {len(imagenes)} imagen(es) correspondientes a las distintas caras de UN MISMO envase. Debes consolidar y cruzar toda la información visible entre todas las caras antes de emitir cada juicio.
                    
                    Parámetros físicos del envase:
                    - Naturaleza del alimento: {tipo_alimento}
                    - Dimensiones cara principal: {ancho_cm} cm x {alto_cm} cm (Área: {area_cm2} cm²).
                    
                    REGLAS TÉCNICAS Y NORMATIVAS OBLIGATORIAS:
                    1. **Cruce Multicara:** No evalúes cada foto por separado; integra los datos de todas las caras (ej. cruza los ingredientes de la contraetiqueta con los sellos "ALTO EN" y claims de la cara frontal). Si algún dato obligatorio del Art. 107 o 115 no aparece en ninguna de las imágenes subidas, repórtalo como faltante indicando que debe verificarse si está en otra cara no fotografiada.
                    2. **Lote y Fechas en Artes Pre-Imprenta:** En artes de imprenta el lote y las fechas de elaboración/vencimiento se imprimen en línea (inkjet/láser). No exijas la fecha definitiva impresa; verifica si existe la leyenda de referencia (ej. "Ver envase / tapa / borde") o una zona reservada para fechador.
                    3. **Sellos Oficiales (Art. 120 bis DS 977/96):** Los sellos en Chile son exclusivamente OCTÓGONOS negros con borde blanco (NUNCA rombos) y las únicas 4 leyendas legales son: "ALTO EN CALORÍAS", "ALTO EN GRASAS SATURADAS", "ALTO EN AZÚCARES" y "ALTO EN SODIO". Jamás uses "Alto en energía".
                    4. **Regla de Adición (Art. 120 bis):** Un alimento SOLO lleva sellos "ALTO EN" si en sus ingredientes se le han adicionado sodio, azúcares, miel, jarabes o grasas saturadas (o ingredientes que los contengan). Si es un alimento sin adición de nutrientes críticos, NO lleva sellos aunque supere los límites por 100 g/ml.
                    
                    Entrega un informe estructurado en Markdown con semáforo (✅ CUMPLE / ⚠️ OBSERVACIÓN / 🚨 HALLAZGO CRÍTICO):
                    
                    1. **Denominación del alimento y Contenido Neto (Art. 107 a, b):** ¿Refleja su verdadera naturaleza? ¿El contenido neto está en unidades métricas (g, kg, ml, l) en la cara principal?
                    2. **Lista de Ingredientes y Aditivos (Art. 107 e):** ¿Está precedida por "Ingredientes:"? ¿Los aditivos indican función y nombre específico o código SIN/INS?
                    3. **Declaración de Alérgenos (Art. 107 h):** Verifica presencia de cereales con gluten, leche, huevo, soya, maní, frutos secos, pescado, crustáceos o sulfitos, y si están destacados en **negrita** o en frase "Contiene..." inmediatamente debajo.
                    4. **Trazabilidad, Espacio de Fechador, Origen y Resolución Sanitaria (Art. 107 c, d, f, g, i):** Revisa leyenda/espacio para lote y fechas, país de origen, fabricante/importador y N° de Resolución Sanitaria SEREMI.
                    5. **Tabla Nutricional (Art. 115):** Verifica declaración por 100 g/ml y por porción, porciones por envase, medida casera y nutrientes obligatorios.
                    6. **Sellos "ALTO EN" (Art. 120 bis DS 977/96 - Etapa 3):** Cruza ingredientes (adición) + tabla nutricional (límites Etapa 3: Sólidos >=275 kcal, >=400 mg sodio, >=10 g azúcares, >=4 g grasas sat. | Líquidos >=70 kcal, >=100 mg sodio, >=5 g azúcares, >=3 g grasas sat.) + superficie cara principal ({area_cm2} cm², exento si < 30 cm²) contra los octógonos presentes en el frente.
                    7. **Descriptores Nutricionales y Legibilidad (Art. 106 y 120):** Verifica ausencia de claims prohibidos ("Bajo en...", "Libre de...") sobre nutrientes con sello "ALTO EN" y recuerda tamaño mínimo de letra (1,5 mm general o 1 mm si cara principal < 10 cm²).
                    
                    Finaliza con un **Resumen Ejecutivo para el Diseñador / Imprenta** con acciones concretas antes de aprobar la prueba de color.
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

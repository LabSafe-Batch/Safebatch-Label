import streamlit as st
from google import genai
from PIL import Image

# 1. Configuración visual de la página
st.set_page_config(page_title="SafeBatch Label™ | Auditoría RSA", page_icon="🏷️", layout="wide")

st.title("🏷️ SafeBatch Label™")
st.subheader("Auditoría Pre-Imprenta de Etiquetado Nutricional (RSA DS 977/96 & Ley 20.606)")
st.markdown("Sube el arte final o una foto nítida de tu etiqueta para detectar hallazgos regulatorios antes de imprimir.")

# 2. Barra lateral: Datos físicos del envase
with st.sidebar:
    st.header("📐 Datos del Envase")
    tipo_alimento = st.selectbox("Naturaleza del alimento", ["Sólido (g)", "Líquido (ml)"])
    ancho_cm = st.number_input("Ancho cara principal (cm)", min_value=1.0, value=10.0, step=0.5)
    alto_cm = st.number_input("Alto cara principal (cm)", min_value=1.0, value=15.0, step=0.5)
    area_cm2 = round(ancho_cm * alto_cm, 2)
    st.info(f"Superficie cara principal: **{area_cm2} cm²**")

# 3. Área principal: Carga de imagen y ejecución
col1, col2 = st.columns([1, 1.2])

with col1:
    st.markdown("### 1. Carga el arte de tu etiqueta")
    archivo_subido = st.file_uploader("Formatos aceptados: JPG, JPEG, PNG", type=["jpg", "jpeg", "png"])
    
    if archivo_subido is not None:
        imagen = Image.open(archivo_subido)
        st.image(imagen, caption="Vista previa de la etiqueta cargada", use_container_width=True)

with col2:
    st.markdown("### 2. Informe de Auditoría Regulatoria")
    
    if st.button("🔍 Auditar Etiqueta Ahora", type="primary", use_container_width=True):
        if "GEMINI_API_KEY" not in st.secrets:
            st.error("⚠️ Falta configurar GEMINI_API_KEY en los Secrets de Streamlit Cloud.")
        elif archivo_subido is None:
            st.warning("⚠️ Primero debes subir una imagen de la etiqueta.")
        else:
            with st.spinner("Analizando cumplimiento según RSA DS 977/96 y Ley 20.606..."):
                try:
                    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
                    
                    prompt_auditoria = f"""
                    Actúa como un Ingeniero en Alimentos experto en regulación sanitaria chilena (Reglamento Sanitario de los Alimentos DS 977/96 y Ley 20.606 sobre composición nutricional y sellos "ALTO EN").
                    
                    Debes auditar la etiqueta adjunta considerando estos datos físicos del envase:
                    - Naturaleza del alimento: {tipo_alimento}
                    - Dimensiones cara principal: {ancho_cm} cm x {alto_cm} cm (Área: {area_cm2} cm²).
                    
                    Evalúa rigorosamente punto por punto y entrega un informe estructurado en Markdown con semáforo (✅ CUMPLE / ⚠️ OBSERVACIÓN / 🚨 HALLAZGO CRÍTICO):
                    
                    1. **Denominación del alimento y Contenido Neto (Art. 107 a, b):** ¿Refleja su verdadera naturaleza? ¿El contenido neto está en unidades métricas (g, kg, ml, l) en la cara principal?
                    2. **Lista de Ingredientes y Aditivos (Art. 107 e):** ¿Está precedida por "Ingredientes:"? ¿Los aditivos indican función y nombre específico o código SIN/INS?
                    3. **Declaración de Alérgenos (Art. 107 h):** Verifica si menciona cereales con gluten, leche, huevo, soya, maní, frutos secos, pescado, crustáceos o sulfitos, y si están destacados en **negrita** o en frase "Contiene..." inmediatamente debajo.
                    4. **Trazabilidad, Origen y Resolución Sanitaria (Art. 107 c, d, f, g, i):** ¿Se visualizan espacios o textos para lote, fecha de elaboración/vencimiento, país de origen, datos del fabricante/importador y N° de Resolución Sanitaria SEREMI?
                    5. **Tabla Nutricional (Art. 115):** ¿Declara valores por 100 g/ml y por porción? ¿Incluye porciones por envase, medida casera y todos los nutrientes obligatorios (Energía, proteínas, grasas totales, saturadas, mono/poliinsaturadas si aplica, colesterol, hidratos disponibles, azúcares totales y sodio)?
                    6. **Sellos "ALTO EN" (Ley 20.606 - Etapa 3):** Compara los valores de la tabla nutricional por 100 g/ml contra los límites vigentes (Sólidos: >=275 kcal, >=400 mg sodio, >=10 g azúcares, >=4 g grasas sat. | Líquidos: >=70 kcal, >=100 mg sodio, >=5 g azúcares, >=3 g grasas sat.). Indica qué sellos DEBE llevar, si coinciden con los dibujados en la etiqueta, y verifica si por el área de la cara principal ({area_cm2} cm²) corresponde llevar sellos (exento si es < 30 cm²).
                    7. **Descriptores Nutricionales y Legibilidad (Art. 106 y 120):** Verifica que no existan claims prohibidos (ej. "Bajo en...", "Libre de...") sobre nutrientes que tengan sello "ALTO EN", y advierte sobre el tamaño mínimo de letra exigido (1,5 mm general o 1 mm si cara principal < 10 cm²).
                    
                    Finaliza con un **Resumen Ejecutivo para el Diseñador / Imprenta** con acciones concretas antes de imprimir.
                    """
                    
                    # Consulta dinámicamente los modelos activos de la cuenta que soportan visión/texto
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
                                contents=[imagen, prompt_auditoria]
                            )
                            break
                        except Exception as err:
                            if "503" in str(err) or "UNAVAILABLE" in str(err) or "404" in str(err) or "429" in str(err):
                                continue
                            raise err
                    
                    if respuesta is not None:
                        st.success("¡Auditoría completada!")
                        st.markdown(respuesta.text)
                    else:
                        st.warning("⚠️ Los servidores de IA tienen alta demanda en este momento. Espera 15 segundos y vuelve a presionar el botón.")
                        
                except Exception as e:
                    st.error(f"Ocurrió un error al analizar la imagen: {e}")

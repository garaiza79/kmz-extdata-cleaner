"""
KML/KMZ ExtendedData Cleaner
=============================
Aplicación web para eliminar bloques <ExtendedData> de archivos KML y KMZ.
Útil para limpiar popups no deseados en Google Earth.

Deploy: Streamlit Community Cloud
Repo: github.com/tu-usuario/kmz-extdata-cleaner
"""

import streamlit as st
import zipfile
import os
import io
import shutil
import tempfile
from xml.etree import ElementTree as ET

# ─── Configuración de página ───
st.set_page_config(
    page_title="KMZ ExtendedData Cleaner",
    page_icon="🗺️",
    layout="centered"
)

# ─── Estilos CSS personalizados ───
st.markdown("""
<style>
    /* Encabezado */
    .main-header {
        text-align: center;
        padding: 1rem 0;
    }
    .main-header h1 {
        color: #1a1a2e;
        font-size: 2rem;
    }
    .main-header p {
        color: #666;
        font-size: 1.1rem;
    }
    /* Tarjeta de resultados */
    .result-card {
        background: #f0f7f0;
        border-left: 4px solid #28a745;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }
    .result-card-warning {
        background: #fff8e1;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 1rem 0;
    }
    /* Footer */
    .footer {
        text-align: center;
        color: #999;
        font-size: 0.85rem;
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid #eee;
    }
</style>
""", unsafe_allow_html=True)


# ─── Funciones principales ───

def eliminar_extendeddata(root, ns):
    """Elimina todos los bloques <ExtendedData> de un árbol XML."""
    contador = 0
    # Buscar con y sin namespace
    for tag in [f'{ns}ExtendedData', 'ExtendedData']:
        for parent in root.iter():
            children_to_remove = [child for child in parent if child.tag == tag]
            for child in children_to_remove:
                parent.remove(child)
                contador += 1
    return contador


def procesar_kml_bytes(kml_bytes):
    """Procesa un archivo KML (bytes) y retorna los bytes limpios + contador."""
    tree = ET.parse(io.BytesIO(kml_bytes))
    root = tree.getroot()

    # Detectar namespace
    ns = ''
    if root.tag.startswith('{'):
        ns = root.tag.split('}')[0] + '}'

    contador = eliminar_extendeddata(root, ns)

    # Escribir a bytes
    output = io.BytesIO()
    tree.write(output, xml_declaration=True, encoding='UTF-8')
    return output.getvalue(), contador


def procesar_kmz(kmz_bytes):
    """Procesa un archivo KMZ (bytes) y retorna los bytes limpios + contador."""
    total_eliminados = 0

    with tempfile.TemporaryDirectory() as carpeta_temp:
        # Extraer KMZ
        with zipfile.ZipFile(io.BytesIO(kmz_bytes), 'r') as zip_ref:
            zip_ref.extractall(carpeta_temp)

        # Procesar cada KML dentro del KMZ
        for raiz, dirs, archivos in os.walk(carpeta_temp):
            for archivo in archivos:
                if archivo.lower().endswith('.kml'):
                    ruta_kml = os.path.join(raiz, archivo)
                    with open(ruta_kml, 'rb') as f:
                        kml_bytes_content = f.read()

                    kml_limpio, contador = procesar_kml_bytes(kml_bytes_content)
                    total_eliminados += contador

                    with open(ruta_kml, 'wb') as f:
                        f.write(kml_limpio)

        # Reempaquetar KMZ
        output_kmz = io.BytesIO()
        with zipfile.ZipFile(output_kmz, 'w', zipfile.ZIP_DEFLATED) as zip_out:
            for raiz, dirs, archivos in os.walk(carpeta_temp):
                for archivo in archivos:
                    ruta_completa = os.path.join(raiz, archivo)
                    ruta_en_zip = os.path.relpath(ruta_completa, carpeta_temp)
                    zip_out.write(ruta_completa, ruta_en_zip)

        return output_kmz.getvalue(), total_eliminados


# ─── Interfaz principal ───

st.markdown("""
<div class="main-header">
    <h1>🗺️ KMZ ExtendedData Cleaner</h1>
    <p>Elimina los bloques <code>&lt;ExtendedData&gt;</code> de archivos KML y KMZ<br>
    para limpiar los popups de tablas no deseadas en Google Earth.</p>
</div>
""", unsafe_allow_html=True)

# Upload
uploaded_file = st.file_uploader(
    "Sube tu archivo KML o KMZ",
    type=["kml", "kmz"],
    help="Arrastra o selecciona un archivo .kml o .kmz"
)

if uploaded_file is not None:
    file_bytes = uploaded_file.read()
    file_name = uploaded_file.name
    extension = os.path.splitext(file_name)[1].lower()
    file_size_kb = len(file_bytes) / 1024

    st.info(f"📄 **{file_name}** — {file_size_kb:.1f} KB")

    # Botón de procesar
    if st.button("🧹 Eliminar ExtendedData", type="primary", use_container_width=True):
        with st.spinner("Procesando archivo..."):
            try:
                if extension == '.kml':
                    resultado_bytes, total = procesar_kml_bytes(file_bytes)
                    nombre_salida = file_name.replace('.kml', '_sin_extdata.kml')
                    mime_type = "application/vnd.google-earth.kml+xml"
                elif extension == '.kmz':
                    resultado_bytes, total = procesar_kmz(file_bytes)
                    nombre_salida = file_name.replace('.kmz', '_sin_extdata.kmz')
                    mime_type = "application/vnd.google-earth.kmz"
                else:
                    st.error("Formato no soportado. Usa .kml o .kmz")
                    st.stop()

                # Mostrar resultados
                if total > 0:
                    resultado_size_kb = len(resultado_bytes) / 1024
                    reduccion = ((file_size_kb - resultado_size_kb) / file_size_kb) * 100 if file_size_kb > 0 else 0

                    st.markdown(f"""
                    <div class="result-card">
                        <strong>✅ Proceso completado</strong><br>
                        Se eliminaron <strong>{total}</strong> bloques de ExtendedData.<br>
                        Tamaño: {file_size_kb:.1f} KB → {resultado_size_kb:.1f} KB
                        ({reduccion:.1f}% de reducción)
                    </div>
                    """, unsafe_allow_html=True)

                    st.download_button(
                        label=f"⬇️ Descargar {nombre_salida}",
                        data=resultado_bytes,
                        file_name=nombre_salida,
                        mime=mime_type,
                        use_container_width=True
                    )
                else:
                    st.markdown("""
                    <div class="result-card-warning">
                        <strong>ℹ️ No se encontraron bloques ExtendedData</strong><br>
                        El archivo ya está limpio o no contiene datos extendidos.
                    </div>
                    """, unsafe_allow_html=True)

            except ET.ParseError as e:
                st.error(f"Error al leer el XML: {e}")
            except zipfile.BadZipFile:
                st.error("El archivo KMZ está dañado o no es un ZIP válido.")
            except Exception as e:
                st.error(f"Error inesperado: {e}")

# ─── Sección informativa ───
with st.expander("ℹ️ ¿Qué es ExtendedData?"):
    st.markdown("""
    Cuando exportas datos desde QGIS, MapInfo u otros programas GIS, los archivos 
    KML/KMZ pueden incluir bloques `<ExtendedData>` con atributos de la tabla 
    de datos original.

    En Google Earth, esto genera una **tabla popup** que aparece al hacer clic 
    en un elemento, mostrando campos como "name", "folder", "strands", etc.

    Esta herramienta **elimina esos bloques** para que los popups queden limpios, 
    conservando la geometría y los estilos del archivo original.
    """)

# Footer
st.markdown("""
<div class="footer">
    Flō Networks — Herramientas GIS<br>
    Hecho con Streamlit
</div>
""", unsafe_allow_html=True)

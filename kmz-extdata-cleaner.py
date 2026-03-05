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
    for tag in [f'{ns}ExtendedData', 'ExtendedData']:
        for parent in root.iter():
            children_to_remove = [child for child in parent if child.tag == tag]
            for child in children_to_remove:
                parent.remove(child)
                contador += 1
    return contador


def eliminar_descriptions(root, ns):
    """Elimina todos los bloques <description> de Placemarks."""
    contador = 0
    for tag in [f'{ns}description', 'description']:
        for parent in root.iter():
            children_to_remove = [child for child in parent if child.tag == tag]
            for child in children_to_remove:
                parent.remove(child)
                contador += 1
    return contador


def procesar_kml_bytes(kml_bytes, remove_descriptions=False):
    """Procesa un archivo KML (bytes) y retorna los bytes limpios + contadores."""
    tree = ET.parse(io.BytesIO(kml_bytes))
    root = tree.getroot()

    # Detectar namespace
    ns = ''
    if root.tag.startswith('{'):
        ns = root.tag.split('}')[0] + '}'

    ext_count = eliminar_extendeddata(root, ns)
    desc_count = 0
    if remove_descriptions:
        desc_count = eliminar_descriptions(root, ns)

    # Escribir a bytes
    output = io.BytesIO()
    tree.write(output, xml_declaration=True, encoding='UTF-8')
    return output.getvalue(), ext_count, desc_count


def procesar_kmz(kmz_bytes, remove_descriptions=False):
    """Procesa un archivo KMZ (bytes) y retorna los bytes limpios + contadores."""
    total_ext = 0
    total_desc = 0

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

                    kml_limpio, ext_count, desc_count = procesar_kml_bytes(
                        kml_bytes_content, remove_descriptions)
                    total_ext += ext_count
                    total_desc += desc_count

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

        return output_kmz.getvalue(), total_ext, total_desc


# ─── Interfaz principal ───

st.markdown("""
<div class="main-header">
    <h1>🗺️ KMZ Data Cleaner</h1>
    <p>Elimina <code>&lt;ExtendedData&gt;</code> y <code>&lt;description&gt;</code> de archivos KML y KMZ<br>
    para limpiar los popups no deseados en Google Earth.</p>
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

    # Opciones
    remove_descriptions = st.checkbox(
        "🧹 También eliminar todas las descripciones (`<description>`)",
        value=True,
        help="Remueve el contenido del popup que aparece al hacer clic en líneas o puntos"
    )

    # Botón de procesar
    if st.button("🧹 Limpiar archivo", type="primary", use_container_width=True):
        with st.spinner("Procesando archivo..."):
            try:
                if extension == '.kml':
                    resultado_bytes, total_ext, total_desc = procesar_kml_bytes(
                        file_bytes, remove_descriptions)
                    nombre_salida = file_name.replace('.kml', '_limpio.kml')
                    mime_type = "application/vnd.google-earth.kml+xml"
                elif extension == '.kmz':
                    resultado_bytes, total_ext, total_desc = procesar_kmz(
                        file_bytes, remove_descriptions)
                    nombre_salida = file_name.replace('.kmz', '_limpio.kmz')
                    mime_type = "application/vnd.google-earth.kmz"
                else:
                    st.error("Formato no soportado. Usa .kml o .kmz")
                    st.stop()

                total = total_ext + total_desc

                # Mostrar resultados
                if total > 0:
                    resultado_size_kb = len(resultado_bytes) / 1024
                    reduccion = ((file_size_kb - resultado_size_kb) / file_size_kb) * 100 if file_size_kb > 0 else 0

                    detalle = ""
                    if total_ext > 0:
                        detalle += f"🗑️ <strong>{total_ext}</strong> bloques ExtendedData eliminados<br>"
                    if total_desc > 0:
                        detalle += f"🗑️ <strong>{total_desc}</strong> descripciones eliminadas<br>"

                    st.markdown(f"""
                    <div class="result-card">
                        <strong>✅ Proceso completado</strong><br>
                        {detalle}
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
                        <strong>ℹ️ No se encontraron bloques para eliminar</strong><br>
                        El archivo ya está limpio.
                    </div>
                    """, unsafe_allow_html=True)

            except ET.ParseError as e:
                st.error(f"Error al leer el XML: {e}")
            except zipfile.BadZipFile:
                st.error("El archivo KMZ está dañado o no es un ZIP válido.")
            except Exception as e:
                st.error(f"Error inesperado: {e}")

# ─── Sección informativa ───
with st.expander("ℹ️ ¿Qué limpia esta herramienta?"):
    st.markdown("""
    **ExtendedData** — Cuando exportas datos desde QGIS, MapInfo u otros programas GIS, 
    los archivos KML/KMZ pueden incluir bloques `<ExtendedData>` con atributos de la tabla 
    de datos original. En Google Earth, esto genera una **tabla popup** al hacer clic 
    en un elemento, mostrando campos como "name", "folder", "strands", etc.

    **Description** — El bloque `<description>` contiene texto o HTML que aparece en el 
    popup al hacer clic en cualquier línea o punto. Puede incluir tablas, enlaces o texto 
    que no necesitas ver.

    Esta herramienta **elimina ambos bloques** para que al hacer clic en un elemento 
    en Google Earth no se muestre ningún dato, conservando la geometría y los estilos 
    del archivo original.
    """)

# Footer
st.markdown("""
<div class="footer">
    Gibran Araiza — Herramientas GIS<br>
    Hecho con Streamlit
</div>
""", unsafe_allow_html=True)

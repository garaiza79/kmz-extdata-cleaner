# 🗺️ KMZ ExtendedData Cleaner

Aplicación web para eliminar bloques `<ExtendedData>` de archivos KML y KMZ.  
Útil para limpiar los popups de tablas no deseadas en Google Earth.

## ¿Qué hace?

Cuando exportas capas desde QGIS, MapInfo u otros programas GIS, los archivos KML/KMZ incluyen bloques `<ExtendedData>` que generan tablas popup en Google Earth. Esta herramienta los elimina, dejando solo la geometría y estilos.

## Cómo publicar en Streamlit Community Cloud

### Paso 1: Crear repositorio en GitHub

1. Ve a [github.com](https://github.com) y crea una cuenta (si no tienes)
2. Click en **"New repository"** (botón verde)
3. Nombre: `kmz-extdata-cleaner`
4. Selecciona **Public**
5. Click en **"Create repository"**

### Paso 2: Subir archivos

Sube estos 3 archivos al repositorio:
- `app.py` — La aplicación
- `requirements.txt` — Dependencias
- `README.md` — Este archivo (opcional)

Puedes subirlos directo desde GitHub:
1. En tu repo, click en **"Add file" → "Upload files"**
2. Arrastra los 3 archivos
3. Click en **"Commit changes"**

### Paso 3: Deploy en Streamlit Cloud

1. Ve a [share.streamlit.io](https://share.streamlit.io)
2. Inicia sesión con tu cuenta de GitHub
3. Click en **"New app"**
4. Selecciona tu repositorio: `kmz-extdata-cleaner`
5. Branch: `main`
6. Main file path: `app.py`
7. Click en **"Deploy!"**

En ~2 minutos tendrás tu app funcionando con una URL pública tipo:  
`https://tu-usuario-kmz-extdata-cleaner.streamlit.app`

### Paso 4: Compartir

Comparte la URL con tus colaboradores. No necesitan instalar nada, solo abrir el link en el navegador.

## Ejecución local (opcional)

```bash
pip install streamlit
streamlit run app.py
```

---
GAH — Herramientas GIS

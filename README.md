# Dashboard interactivo de rotación laboral — IBM HR Analytics

Proyecto académico de la **Tarea 4 — Comunicación de resultados mediante dashboard interactivo**, del curso **Programación para el análisis de datos (203008069)**, Universidad Nacional Abierta y a Distancia (UNAD). Estudiante: **Jorge Ayala Gómez**. Fecha: noviembre-diciembre de 2026.

Este proyecto transforma el análisis exploratorio de datos (EDA) realizado en la Tarea 3 en una aplicación para personal directivo y otras audiencias no técnicas. Utiliza el dataset demostrativo *IBM HR Analytics Employee Attrition & Performance*, con 1.470 registros y 35 variables. El propósito es comunicar asociaciones entre rotación laboral, edad, experiencia e ingresos, sin formular conclusiones causales.

La aplicación se construyó con Python y Streamlit. Permite filtrar por área, condición de rotación y edad; consultar métricas y registros, explorar cuatro gráficos utilizados en la Tarea 3, revisar la prueba de Welch y leer recomendaciones prácticas con dos visualizaciones de apoyo. Los filtros se aplican a los resultados mostrados en las diferentes secciones.

## Dashboard publicado

**Enlace Streamlit:** [AGREGAR AQUÍ LA URL PÚBLICA TRAS EL DEPLOYMENT]

**Captura de pantalla:** [AGREGAR AQUÍ LA IMAGEN TRAS PUBLICAR](capturas/dashboard.png)

> Antes de entregar, sustituir los marcadores anteriores por el enlace real y una captura del dashboard abierto en el navegador.

## Hallazgos principales del EDA

- De 1.470 empleados, 237 registraron rotación (16,12 %).
- La edad promedio fue 33,61 años entre quienes salieron y 37,56 entre quienes permanecieron; la prueba t de Welch encontró una diferencia estadística (t ≈ 5,828; p ≈ 1,38 × 10⁻⁸).
- Los ingresos mensuales promedio fueron aproximadamente 4.787 entre quienes salieron y 6.833 entre quienes permanecieron.
- Experiencia laboral e ingreso mensual mostraron una correlación positiva de aproximadamente 0,77; no es evidencia de causalidad.
- El análisis IQR identificó 114 ingresos atípicos (7,76 %); según el desglose realizado en la Tarea 3, pertenecían a los niveles laborales 4 y 5.

Los datos son demostrativos y no deben utilizarse para tomar decisiones reales sobre personas.

## Estructura del proyecto

```text
app.py
WA_Fn-UseC_-HR-Employee-Attrition.csv  <- debes agregarlo desde la Tarea 3
requirements.txt
README.md
.streamlit/config.toml
capturas/dashboard.png            <- agrégala tras ejecutar el dashboard
```

## Dataset

Para reproducir la aplicación, agrega al mismo directorio de `app.py` el archivo original **`WA_Fn-UseC_-HR-Employee-Attrition.csv`**, tal como se utilizó en la Tarea 3.

Si necesitas volver a descargarlo, hay una copia pública en:
https://github.com/mragpavank/ibm-hr-analytics-attrition-dataset/blob/master/WA_Fn-UseC_-HR-Employee-Attrition.csv

Verifica que tenga **1.470 filas y 35 columnas** y que sea la versión usada en tu notebook. No cambies el nombre del CSV, porque el código lo busca exactamente así.

## Instalación y ejecución local

1. Instala Python 3.10 o superior.
2. Descarga el repositorio y entra en la carpeta del proyecto.
3. Crea un entorno virtual (recomendado):

   ```bash
   python -m venv .venv
   ```

4. Actívalo en Windows: `.venv\Scripts\activate` (Linux/macOS: `source .venv/bin/activate`).
5. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

6. Verifica que esté en la carpeta el archivo CSV del dataset.
7. Inicia el dashboard:

   ```bash
   streamlit run app.py
   ```

8. Abre http://localhost:8501 y prueba los filtros.

## Publicación en Streamlit Community Cloud

1. Crea un repositorio público en GitHub con los archivos anteriores y el CSV.
2. En https://share.streamlit.io, entra con GitHub y crea una app nueva.
3. Selecciona el repositorio, la rama `main` y el archivo principal `app.py`.
4. Publica la aplicación y comprueba que se abre con el enlace público.
5. Agrega la URL y la captura al README y al notebook de la Tarea 4.

## Referencias

- Streamlit. (s. f.). *Streamlit documentation*. https://docs.streamlit.io/
- GitHub. (s. f.). *GitHub Docs*. https://docs.github.com/
- McKinney, W. (2022). *Python for data analysis* (3.ª ed.). O'Reilly Media. https://wesmckinney.com/book/
- Fuente del dataset: *IBM HR Analytics Employee Attrition & Performance*, copia pública disponible en el enlace de la sección Dataset.

## Nota sobre IA

El uso de IA en el proyecto debe documentarse en el notebook de Tarea 4 con los ejercicios T4-A, T4-B y T4-C. Los prompts, salidas y decisiones definitivas deben corresponder a lo que realmente se ejecutó y revisó.

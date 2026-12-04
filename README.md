# Dashboard interactivo de rotación laboral — IBM HR Analytics

**Tarea 4 – Comunicación de resultados mediante dashboard interactivo**  
**Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)  
**Curso:** Programación para el análisis de datos (203008069)  
**Estudiante:** Jorge Ayala Gómez · **Fecha:** diciembre de 2026

Esta aplicación comunica a una audiencia gerencial los resultados del análisis exploratorio de la Tarea 3. Utiliza el dataset demostrativo *IBM HR Analytics Employee Attrition & Performance*, compuesto por 1.470 registros y 35 variables, para explorar asociaciones entre rotación laboral, horas extra, área de trabajo, edad, ingresos y experiencia. Las relaciones observadas **no permiten concluir causalidad**, y el conjunto no representa necesariamente una empresa real.

El dashboard fue desarrollado con Python y Streamlit. Sus filtros por área, situación laboral y edad actualizan indicadores, gráficos y tablas. La portada ejecutiva presenta las tasas de salida por área y según horas extra; otras secciones permiten comparar ingresos entre quienes salen y permanecen, examinar experiencia e ingresos, explorar tablas y consultar la prueba t de Welch con advertencias cuando no hay grupos suficientes.

## Dashboard publicado

**Aplicación:** https://mrayala0927-unad-tarea4-dashboard-app-qduhrr.streamlit.app/

**Captura del dashboard en Streamlit:**

<img width="1915" height="1002" alt="Captura" src="https://github.com/user-attachments/assets/2a41a135-0866-4db1-9ee3-12306a36f798" />


## Hallazgos principales

- De **1.470 empleados**, **237** registran salida (**16,12 %**).
- Las salidas se presentan en aproximadamente **30,5 %** de quienes registran horas extra, frente a **10,4 %** de quienes no registran horas extra. Es una asociación descriptiva, no causal.
- La edad media fue de **33,61 años** entre quienes salieron y de **37,56 años** entre quienes permanecieron; la prueba de Welch de la Tarea 3 arrojó **t ≈ 5,828** y **p ≈ 1,38 × 10⁻⁸**.
- Los ingresos medios fueron aproximadamente **4.787** y **6.833** unidades del dataset entre quienes salieron y permanecieron, respectivamente.
- Experiencia total e ingresos mensuales tienen una **correlación positiva cercana a 0,77** en el conjunto completo. No demuestra causalidad.

## Estructura del proyecto

```text
unad-tarea4-dashboard/
├── app.py                                # Aplicación Streamlit
├── WA_Fn-UseC_-HR-Employee-Attrition.csv # Datos de Tarea 3
├── requirements.txt                      # Dependencias
├── README.md                             # Documentación
├── captura_dashboard.png                 # Captura real del despliegue
└── Tarea4_JorgeAyalaGomez_2204.ipynb     # Evidencias de la tarea
```

## Uso de filtros y lectura de resultados

Los indicadores y visualizaciones se recalculan con la selección actual. Si el filtro deja exclusivamente empleados que salieron o permanecieron, se suspende la comparación de tasas por grupos, ya que un porcentaje de 100 % en ese contexto sería poco informativo. La prueba de Welch requiere que ambas categorías tengan datos suficientes y variación de edades. Las cifras originales de la Tarea 3 se presentan separadamente de las métricas filtradas.

## Instalación local

Se requiere Python 3.10 o superior y el CSV original con ese mismo nombre en la carpeta del proyecto.

```bash
python -m venv .venv
```

En Windows:

```powershell
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

En Linux o macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Abrir http://localhost:8501. Para desplegar en [Streamlit Community Cloud](https://share.streamlit.io), seleccionar este repositorio, rama `main` y archivo principal `app.py`.

## Referencias

- GitHub. (s. f.). *GitHub Docs*. https://docs.github.com/
- McKinney, W. (2022). *Python for data analysis* (3.ª ed.). O'Reilly Media. https://wesmckinney.com/book/
- Streamlit. (s. f.). *Streamlit documentation*. https://docs.streamlit.io/
- Dataset utilizado: *IBM HR Analytics Employee Attrition & Performance*. Copia pública: https://github.com/mragpavank/ibm-hr-analytics-attrition-dataset

## Uso académico de IA

Las evidencias T4-A, T4-B y T4-C y las decisiones tomadas tras revisar sus respuestas están documentadas en `Tarea4_JorgeAyalaGomez_2204.ipynb`. Los textos finales deben corresponder a la ejecución y revisión realizadas por el estudiante.

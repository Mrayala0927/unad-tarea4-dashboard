"""Dashboard de rotación laboral — Tarea 4, UNAD.

Dataset: IBM HR Analytics Employee Attrition & Performance.
Basado en los hallazgos y las variables del EDA de la Tarea 3.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy.stats import ttest_ind


st.set_page_config(
    page_title="Rotación laboral | IBM HR Analytics",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path(__file__).resolve().parent / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
REQUIRED_COLUMNS = {
    "Age", "Attrition", "Department", "JobRole", "JobLevel",
    "MonthlyIncome", "TotalWorkingYears", "OverTime",
}
COLORS = {"No": "#1d766e", "Yes": "#df8d52"}


@st.cache_data(show_spinner=False)
def load_data(path: str) -> pd.DataFrame:
    data = pd.read_csv(path, encoding="utf-8-sig")
    missing = REQUIRED_COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"Al dataset le faltan columnas: {', '.join(sorted(missing))}")
    return data


def attrition_rate(data: pd.DataFrame) -> float:
    if data.empty:
        return 0.0
    return float(data["Attrition"].eq("Yes").mean() * 100)


def fmt_number(value: float, decimals: int = 1) -> str:
    """Formato numérico accesible: separador decimal coma."""
    return f"{value:,.{decimals}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def draw_pie(data: pd.DataFrame):
    counts = data["Attrition"].value_counts().reindex(["No", "Yes"], fill_value=0)
    counts = counts[counts > 0]
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.pie(
        counts,
        labels=["Permanecieron" if x == "No" else "Salieron" for x in counts.index],
        colors=[COLORS[x] for x in counts.index],
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={"edgecolor": "white", "linewidth": 1},
    )
    ax.set_title("Proporción de empleados que salieron")
    fig.tight_layout()
    return fig


def draw_box(data: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.boxplot(
        data=data, x="Attrition", y="MonthlyIncome", order=["No", "Yes"],
        palette=COLORS, hue="Attrition", legend=False, ax=ax,
    )
    ax.set_title("Ingresos mensuales según permanencia")
    ax.set_xlabel("Situación laboral (No: permaneció / Yes: salió)")
    ax.set_ylabel("Ingreso mensual (unidades del dataset)")
    fig.tight_layout()
    return fig


def draw_scatter(data: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.scatterplot(
        data=data, x="TotalWorkingYears", y="MonthlyIncome", hue="Attrition",
        hue_order=["No", "Yes"], palette=COLORS, alpha=0.65,
        s=40, ax=ax,
    )
    ax.set_title("Experiencia laboral frente a ingreso mensual")
    ax.set_xlabel("Años totales de experiencia laboral")
    ax.set_ylabel("Ingreso mensual (unidades del dataset)")
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles, ["Permanecieron" if x == "No" else "Salieron" for x in labels], title="Rotación")
    fig.tight_layout()
    return fig


def draw_level_bars(data: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.barplot(
        data=data, x="JobLevel", y="MonthlyIncome", hue="Attrition",
        hue_order=["No", "Yes"], palette=COLORS, errorbar=None, ax=ax,
    )
    ax.set_title("Ingreso promedio según nivel laboral y permanencia")
    ax.set_xlabel("Nivel laboral")
    ax.set_ylabel("Ingreso mensual promedio")
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles, ["Permanecieron" if x == "No" else "Salieron" for x in labels], title="Rotación")
    fig.tight_layout()
    return fig


def draw_department_rates(data: pd.DataFrame):
    grouped = (
        data.groupby("Department", as_index=False)
        .agg(empleados=("Attrition", "size"), salidas=("Attrition", lambda s: s.eq("Yes").sum()))
    )
    grouped["tasa"] = grouped["salidas"] / grouped["empleados"] * 100
    grouped = grouped.sort_values("tasa", ascending=False)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    sns.barplot(data=grouped, x="tasa", y="Department", color="#1d766e", ax=ax)
    ax.set_xlabel("Empleados que salieron (%)")
    ax.set_ylabel("Área")
    ax.set_title("Porcentaje de salidas por área")
    for i, rate in enumerate(grouped["tasa"]):
        ax.text(rate + 0.25, i, f"{rate:.1f}%", va="center")
    ax.set_xlim(0, max(5, grouped["tasa"].max() * 1.20))
    fig.tight_layout()
    return fig


st.title("📊 ¿Qué características se relacionan con la rotación laboral?")
st.caption("IBM HR Analytics Employee Attrition & Performance · Tarea 4 · UNAD")
st.info(
    "Este conjunto de datos es demostrativo. Las diferencias observadas describen asociaciones; "
    "no permiten afirmar que una variable cause la salida de un empleado.",
    icon="ℹ️",
)

if not DATA_PATH.is_file():
    st.error("No se encontró el archivo CSV del conjunto de datos junto a app.py.")
    st.code(DATA_PATH.name)
    st.markdown("Agrega el CSV original de tu Tarea 3 a la carpeta del proyecto o al repositorio GitHub y vuelve a ejecutar la aplicación.")
    st.stop()

try:
    df = load_data(str(DATA_PATH))
except (ValueError, pd.errors.ParserError, UnicodeError, OSError) as exc:
    st.error(f"No se pudo cargar el dataset: {exc}")
    st.stop()

with st.sidebar:
    st.header("Filtros interactivos")
    st.caption("Todos los indicadores y gráficos usan los filtros seleccionados.")
    department = st.multiselect(
        "Área de la empresa", options=sorted(df["Department"].dropna().unique()),
        default=sorted(df["Department"].dropna().unique()),
    )
    attrition = st.selectbox(
        "Situación laboral", options=["Todos", "Permanecieron", "Salieron"], index=0,
    )
    age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
    age_range = st.slider("Edad (años)", min_value=age_min, max_value=age_max, value=(age_min, age_max))
    st.divider()
    st.caption("Fuente: IBM HR Analytics (dataset demostrativo).")

filtered = df.loc[
    df["Department"].isin(department) & df["Age"].between(*age_range)
].copy()
if attrition != "Todos":
    filtered = filtered[filtered["Attrition"] == ("No" if attrition == "Permanecieron" else "Yes")]

if filtered.empty:
    st.warning("Los filtros seleccionados no contienen registros. Amplía el rango de edad o selecciona más áreas.")
    st.stop()

st.subheader("Indicadores de la selección")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Empleados", fmt_number(len(filtered), 0))
c2.metric("Salieron (%)", fmt_number(attrition_rate(filtered)) + "%")
c3.metric("Edad promedio", fmt_number(filtered["Age"].mean()) + " años")
c4.metric("Ingreso promedio", fmt_number(filtered["MonthlyIncome"].mean(), 0))

tab_explore, tab_visual, tab_test, tab_findings = st.tabs(
    ["🔎 Exploración de datos", "📈 Visualizaciones", "🧪 Validación estadística", "💡 Hallazgos y decisiones"]
)

with tab_explore:
    st.subheader("Exploración de datos")
    st.write("Resumen calculado sobre los registros que cumplen los filtros actuales.")
    m1, m2, m3 = st.columns(3)
    m1.metric("Conteo de registros", fmt_number(len(filtered), 0))
    m2.metric("Desviación estándar de edad", fmt_number(filtered["Age"].std(), 2) if len(filtered) > 1 else "No disponible")
    m3.metric("Desviación estándar de ingreso", fmt_number(filtered["MonthlyIncome"].std(), 2) if len(filtered) > 1 else "No disponible")
    summary = filtered[["Age", "MonthlyIncome", "TotalWorkingYears"]].agg(["count", "mean", "std", "min", "max"])
    st.dataframe(summary.round(2), use_container_width=True)
    st.caption("Conteo, media y desviación estándar se actualizan al modificar los filtros.")
    visible_columns = ["Age", "Attrition", "Department", "JobRole", "JobLevel", "MonthlyIncome", "TotalWorkingYears", "OverTime"]
    st.dataframe(filtered[visible_columns].reset_index(drop=True), use_container_width=True, hide_index=True)

with tab_visual:
    st.subheader("Visualizaciones interactivas")
    st.write("Gráficos recuperados de la Parte 3 de la Tarea 3; cambian según el segmento seleccionado.")
    left, right = st.columns(2)
    with left:
        fig = draw_pie(filtered)
        st.pyplot(fig, clear_figure=True)
        plt.close(fig)
    with right:
        fig = draw_box(filtered)
        st.pyplot(fig, clear_figure=True)
        plt.close(fig)
    fig = draw_scatter(filtered)
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)
    fig = draw_level_bars(filtered)
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)
    st.caption("Los promedios y porcentajes son descriptivos. Grupos pequeños pueden producir resultados inestables.")

with tab_test:
    st.subheader("¿La edad promedio es diferente entre quienes salen y quienes permanecen?")
    st.write(
        "En la Tarea 3 se compararon los promedios de edad de los dos grupos usando una prueba t de Welch. "
        "Aquí repetimos la comparación con los filtros actuales, siempre que existan datos suficientes de ambos grupos."
    )
    ages_no = filtered.loc[filtered["Attrition"].eq("No"), "Age"].dropna()
    ages_yes = filtered.loc[filtered["Attrition"].eq("Yes"), "Age"].dropna()
    tcols = st.columns(3)
    tcols[0].metric("Permanecieron", fmt_number(len(ages_no), 0))
    tcols[1].metric("Salieron", fmt_number(len(ages_yes), 0))
    tcols[2].metric("Diferencia de edad", fmt_number(ages_no.mean() - ages_yes.mean(), 2) + " años" if len(ages_no) and len(ages_yes) else "No disponible")

    if len(ages_no) >= 2 and len(ages_yes) >= 2 and ages_no.nunique() > 1 and ages_yes.nunique() > 1:
        statistic, pvalue = ttest_ind(ages_no, ages_yes, equal_var=False)
        if pd.notna(pvalue):
            st.write(f"Resultado estadístico: **t = {statistic:.3f}**, **p = {pvalue:.3g}**.")
            if pvalue < 0.05:
                st.success("Los datos muestran una diferencia de edad promedio estadísticamente detectable entre los grupos.")
            else:
                st.info("Con esta selección no hay evidencia suficiente para afirmar que las edades promedio son diferentes.")
            st.caption("Se usa un umbral de 0,05. La significación estadística no demuestra causalidad ni importancia práctica.")
        else:
            st.warning("La prueba no puede interpretarse con la variabilidad disponible.")
    else:
        st.warning("Para comparar edades se necesitan al menos dos registros y variación de edad en cada grupo. Prueba el filtro 'Todos'.")
    st.markdown(
        "**Referencia de la Tarea 3 (sin filtros):** edad promedio de 37,56 años entre quienes permanecieron "
        "y 33,61 años entre quienes salieron; t = 5,828; p ≈ 1,38 × 10⁻⁸. "
        "Los resultados son asociaciones observadas, no causas demostradas."
    )

with tab_findings:
    st.subheader("Hallazgos para la toma de decisiones")
    st.markdown("### ¿Qué analicé?")
    st.write(
        "Se revisó un conjunto demostrativo de información laboral que contiene edad, ingreso mensual, "
        "experiencia, cargo, área de trabajo y si el empleado permaneció o salió de la organización. "
        "La muestra original incluye 1.470 empleados. Este tablero permite estudiar grupos concretos "
        "sin confundirlos con resultados de una empresa real."
    )
    st.markdown("### ¿Qué encontré?")
    st.write(
        f"En la selección actual hay {len(filtered)} personas; de ellas, "
        f"{filtered['Attrition'].eq('Yes').sum()} registran salida "
        f"({fmt_number(attrition_rate(filtered))}%). En el conjunto completo, "
        "la proporción de salidas es del 16,12 %. La Tarea 3 encontró que quienes "
        "salieron eran, en promedio, más jóvenes (33,61 frente a 37,56 años) y "
        "presentaban ingresos medios inferiores (4.787 frente a 6.833 unidades del dataset). "
        "También se observó que más experiencia suele acompañarse de ingresos más altos."
    )
    st.markdown("### ¿Qué significa?")
    st.write(
        "Estas diferencias sirven para identificar segmentos que merecen una revisión más profunda. "
        "No significan que tener determinada edad o percibir un salario concreto provoque "
        "la salida del empleo. El cargo, la antigüedad, las horas extra y otros factores "
        "podrían estar relacionados con esos resultados. Además, al filtrar, algunos "
        "grupos quedan pequeños, de modo que conviene interpretar sus porcentajes con cuidado."
    )
    st.markdown("**Experiencia e ingresos — interpretación revisada para público no técnico**")
    st.write(
        "En los datos analizados, los empleados con más años de experiencia suelen recibir "
        "ingresos mensuales más altos. Esto no significa que la experiencia, por sí sola, "
        "explique el salario: también pueden influir el cargo, el nivel laboral y otros "
        "factores. Antes de modificar políticas de remuneración, conviene comparar empleados "
        "de funciones y responsabilidades similares y revisar información adicional."
    )
    st.caption("Esta conclusión procede del EDA completo de la Tarea 3; no se recalcula al aplicar filtros.")
    st.markdown("### ¿Qué se recomendaría?")
    st.write(
        "Primero, examinar por separado las áreas y niveles de cargo con mayor proporción "
        "de salidas, verificando cuántos trabajadores integran cada segmento. Segundo, "
        "recopilar razones de salida y otras características laborales antes de diseñar acciones. "
        "Tercero, contrastar políticas de retención, remuneración y desarrollo profesional "
        "mediante información adicional y seguimiento en el tiempo. Estas son líneas de "
        "investigación, no decisiones automáticas sobre empleados individuales."
    )
    st.markdown("### Dos visualizaciones que apoyan los hallazgos")
    f1, f2 = st.columns(2)
    with f1:
        fig = draw_department_rates(filtered)
        st.pyplot(fig, clear_figure=True)
        plt.close(fig)
    with f2:
        fig = draw_box(filtered)
        st.pyplot(fig, clear_figure=True)
        plt.close(fig)
    st.caption("Los gráficos y los valores de la selección cambian con los filtros; los resultados históricos citados de la Tarea 3 corresponden al dataset completo.")

st.divider()
st.caption("UNAD · Programación para el análisis de datos · Jorge Ayala Gómez · Tarea 4 · 2026")

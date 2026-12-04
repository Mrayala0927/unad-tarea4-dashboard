"""Dashboard ejecutivo de rotación laboral — UNAD, Tarea 4.

Fuente: IBM HR Analytics Employee Attrition & Performance (datos demostrativos).
Las asociaciones mostradas no permiten inferir causalidad.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy.stats import ttest_ind

st.set_page_config(page_title="Rotación laboral | IBM HR Analytics", page_icon="📊", layout="wide")

CSV = Path(__file__).resolve().parent / "WA_Fn-UseC_-HR-Employee-Attrition.csv"
COLUMNS = {"Age", "Attrition", "Department", "JobRole", "JobLevel", "MonthlyIncome", "TotalWorkingYears", "OverTime"}
COLORS = {"No": "#18746a", "Yes": "#de8057"}
AREAS = {"Human Resources": "Recursos humanos", "Research & Development": "Investigación y desarrollo", "Sales": "Ventas"}
LABELS = {"No": "Permanecieron", "Yes": "Salieron"}


@st.cache_data(show_spinner=False)
def load_data(csv_path: str) -> pd.DataFrame:
    data = pd.read_csv(csv_path, encoding="utf-8-sig")
    missing = COLUMNS - set(data.columns)
    if missing:
        raise ValueError(f"Faltan columnas en el CSV: {', '.join(sorted(missing))}")
    return data


def format_number(value, decimals=1):
    if pd.isna(value):
        return "No disponible"
    return f"{value:,.{decimals}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def rate(data):
    return data["Attrition"].eq("Yes").mean() * 100 if len(data) else float("nan")


def categorical_rates(data, col):
    result = (
        data.groupby(col).agg(
            cantidad=("Attrition", "size"),
            salidas=("Attrition", lambda x: x.eq("Yes").sum()),
        )
    )
    result["tasa"] = 100 * result["salidas"] / result["cantidad"]
    return result.reset_index()


def draw_rates_by_department(data):
    rates = categorical_rates(data, "Department").sort_values("tasa", ascending=False)
    fig, ax = plt.subplots(figsize=(8.5, 4.0))
    y_labels = [AREAS.get(x, x) for x in rates["Department"]]
    sns.barplot(x=rates["tasa"], y=y_labels, color="#18746a", ax=ax)
    for i, row in enumerate(rates.itertuples()):
        ax.text(row.tasa + 0.4, i, f"{row.tasa:.1f}%  (n={row.cantidad})", va="center", fontsize=9)
    ax.set_xlim(0, max(8, rates["tasa"].max() * 1.43))
    ax.set_xlabel("Porcentaje de empleados que salieron")
    ax.set_ylabel("Área")
    ax.set_title("¿En qué áreas hay mayor proporción de salidas?")
    fig.tight_layout()
    return fig, rates


def draw_rates_by_overtime(data):
    rates = categorical_rates(data, "OverTime")
    rates["grupo"] = rates["OverTime"].map({"Yes": "Con horas extra", "No": "Sin horas extra"})
    order = [x for x in ("Con horas extra", "Sin horas extra") if x in rates["grupo"].values]
    rates["grupo"] = pd.Categorical(rates["grupo"], categories=order, ordered=True)
    rates = rates.sort_values("grupo")
    fig, ax = plt.subplots(figsize=(8.5, 4.0))
    sns.barplot(data=rates, x="grupo", y="tasa", color="#de8057", ax=ax)
    for i, row in enumerate(rates.itertuples()):
        ax.text(i, row.tasa + 0.7, f"{row.tasa:.1f}%\n(n={row.cantidad})", ha="center", fontsize=10)
    ax.set_ylim(0, max(12, rates["tasa"].max() * 1.28))
    ax.set_xlabel("Horas extra")
    ax.set_ylabel("Empleados que salieron (%)")
    ax.set_title("Salidas según trabajo en horas extra")
    fig.tight_layout()
    return fig, rates


def draw_income_box(data):
    fig, ax = plt.subplots(figsize=(9, 4.7))
    sns.boxplot(
        data=data, x="Attrition", y="MonthlyIncome", hue="Attrition",
        order=["No", "Yes"], hue_order=["No", "Yes"],
        palette=COLORS, legend=False, ax=ax,
    )
    ax.set_xticks([0, 1], ["Permanecieron", "Salieron"])
    ax.set_xlabel("Situación laboral")
    ax.set_ylabel("Ingreso mensual (unidades del dataset)")
    ax.set_title("¿Cómo difieren los ingresos entre ambos grupos?")
    fig.tight_layout()
    return fig


def draw_experience_scatter(data):
    fig, ax = plt.subplots(figsize=(9, 5.2))
    sns.scatterplot(
        data=data, x="TotalWorkingYears", y="MonthlyIncome", hue="Attrition",
        hue_order=["No", "Yes"], palette=COLORS, alpha=0.58, s=40, ax=ax,
    )
    ax.set_title("Años de experiencia e ingreso mensual")
    ax.set_xlabel("Experiencia laboral total (años)")
    ax.set_ylabel("Ingreso mensual (unidades del dataset)")
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles, [LABELS.get(x, x) for x in labels], title="Situación laboral")
    fig.tight_layout()
    return fig


def draw_level_bars(data):
    fig, ax = plt.subplots(figsize=(9, 4.8))
    sns.barplot(data=data, x="JobLevel", y="MonthlyIncome", hue="Attrition",
                hue_order=["No", "Yes"], palette=COLORS, errorbar=None, ax=ax)
    ax.set_title("Ingreso medio por nivel laboral y situación")
    ax.set_xlabel("Nivel laboral")
    ax.set_ylabel("Ingreso mensual medio")
    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles, [LABELS.get(x, x) for x in labels], title="Situación laboral")
    fig.tight_layout()
    return fig


def draw_pie(data):
    counts = data["Attrition"].value_counts().reindex(["No", "Yes"], fill_value=0)
    counts = counts[counts > 0]
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    ax.pie(counts, labels=[LABELS[x] for x in counts.index],
           colors=[COLORS[x] for x in counts.index],
           autopct="%1.1f%%", startangle=90,
           wedgeprops={"edgecolor": "white"})
    ax.set_title("Proporción de permanencia y salida")
    fig.tight_layout()
    return fig


st.title("📊 ¿Qué características se relacionan con la rotación laboral?")
st.caption("IBM HR Analytics Employee Attrition & Performance · Tarea 4 · UNAD")
st.info("Datos demostrativos: las asociaciones no indican que una variable cause la salida de un empleado.")

if not CSV.exists():
    st.error("No se encontró el archivo CSV junto a app.py.")
    st.code(CSV.name)
    st.stop()

try:
    df = load_data(str(CSV))
except (ValueError, pd.errors.ParserError, OSError, UnicodeError) as exc:
    st.error(f"No fue posible leer el CSV: {exc}")
    st.stop()

with st.sidebar:
    st.header("Filtros interactivos")
    st.caption("Todas las métricas y los gráficos dinámicos reflejan los filtros activos.")
    departments = st.multiselect("Área de la empresa",
        options=sorted(df["Department"].dropna().unique()),
        default=sorted(df["Department"].dropna().unique()),
        format_func=lambda x: AREAS.get(x, x))
    attrition = st.selectbox("Situación laboral", ["Todos", "Permanecieron", "Salieron"])
    age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
    age_range = st.slider("Edad (años)", age_min, age_max, (age_min, age_max))
    st.divider()
    st.caption("Fuente: IBM HR Analytics (dataset demostrativo).")

filtered = df[df["Department"].isin(departments) & df["Age"].between(*age_range)].copy()
if attrition != "Todos":
    filtered = filtered[filtered["Attrition"].eq("No" if attrition == "Permanecieron" else "Yes")]

if filtered.empty:
    st.warning("No hay empleados con esta combinación de filtros. Amplía la selección.")
    st.stop()

st.subheader("Indicadores de la selección")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Empleados", format_number(len(filtered), 0))
m2.metric("Salieron (%)", format_number(rate(filtered)) + "%")
m3.metric("Edad promedio", format_number(filtered["Age"].mean()) + " años")
m4.metric("Ingreso promedio", format_number(filtered["MonthlyIncome"].mean(), 0))

# La narrativa ejecutiva y sus dos visualizaciones aparecen en primer lugar.
tab_findings, tab_visual, tab_explore, tab_test = st.tabs([
    "💡 Hallazgos clave", "📊 Visualizaciones", "🔎 Exploración de datos", "🧪 Validación estadística",
])

with tab_findings:
    st.header("Hallazgos para la toma de decisiones")
    st.markdown("### ¿Qué analicé?")
    st.write(
        "Se examinaron 1.470 registros de un conjunto demostrativo de recursos humanos. "
        "Incluyen edad, ingresos, área, cargo, experiencia, horas extra y situación laboral. "
        "El objetivo es encontrar patrones que orienten preguntas de gestión del talento, no "
        "tomar decisiones automáticas sobre personas. Los filtros permiten observar segmentos."
    )
    st.markdown("### ¿Qué encontré?")
    st.write(
        f"En la selección actual hay {len(filtered)} empleados, de los cuales "
        f"{filtered['Attrition'].eq('Yes').sum()} salieron ({format_number(rate(filtered))}%). "
        "En el conjunto original, 237 de 1.470 personas registraron salida (16,12%). "
        "La proporción de salidas fue aproximadamente 30,5% entre quienes registraron "
        "horas extra, frente a 10,4% entre quienes no las registraron. "
        "También se observaron diferencias por área, edad e ingresos."
    )
    st.markdown("### ¿Qué significa?")
    st.write(
        "Las horas extra y otras condiciones laborales aparecen asociadas con la rotación "
        "en estos datos, pero no sabemos si la provocan. Los tamaños de cada grupo "
        "son importantes: un porcentaje alto basado en pocos empleados puede engañar. "
        "Estas cifras corresponden a un conjunto demostrativo, no a una empresa real."
    )
    st.markdown("### ¿Qué se recomendaría?")
    st.write(
        "Como primera acción analítica, examinar las jornadas de trabajo en los grupos "
        "con más salidas y contrastarlas con cargo, remuneración y antigüedad. "
        "También conviene investigar las razones de renuncia, escuchar a los equipos "
        "y validar los patrones con datos reales y seguimiento temporal. "
        "No se recomienda decidir sobre individuos basándose en este dashboard."
    )
    st.markdown("### Dos visualizaciones de los hallazgos prioritarios")
    if filtered["Attrition"].nunique() < 2:
        st.info(
            "Seleccionaste una sola situación laboral. Para comparar tasas de salida "
            "entre áreas y grupos de horas extra, cambia el filtro a «Todos»."
        )
    else:
        a, b = st.columns(2)
        with a:
            fig, by_dept = draw_rates_by_department(filtered)
            st.pyplot(fig, clear_figure=True)
            plt.close(fig)
            top = by_dept.sort_values("tasa", ascending=False).iloc[0]
            st.caption(
                f"En la selección, {AREAS.get(top['Department'], top['Department'])} "
                f"registra {format_number(top['tasa'])}% de salidas "
                f"entre {int(top['cantidad'])} empleados. Es una comparación, no una causa."
            )
        with b:
            fig, by_ot = draw_rates_by_overtime(filtered)
            st.pyplot(fig, clear_figure=True)
            plt.close(fig)
            if len(by_ot) == 2:
                ot_yes = by_ot[by_ot["OverTime"].eq("Yes")].iloc[0]
                ot_no = by_ot[by_ot["OverTime"].eq("No")].iloc[0]
                st.caption(
                    f"En la selección, la tasa es {format_number(ot_yes['tasa'])}% "
                    f"con horas extra (n={int(ot_yes['cantidad'])}) y "
                    f"{format_number(ot_no['tasa'])}% sin ellas "
                    f"(n={int(ot_no['cantidad'])}). No implica causalidad."
                )
            else:
                st.caption("Solo está representada una categoría de horas extra en esta selección.")
    st.markdown("**Experiencia e ingresos — conclusión corregida del ejercicio T4-C.**")
    st.write(
        "En los datos analizados, los empleados con más años de experiencia suelen recibir "
        "ingresos mensuales más altos. Esto no significa que la experiencia, por sí sola, "
        "explique el salario: también pueden influir el cargo, el nivel laboral y otros "
        "factores. Antes de modificar políticas de remuneración, conviene comparar empleados "
        "de funciones y responsabilidades similares y revisar información adicional."
    )
    st.caption("Referencia del EDA completo: correlación experiencia–ingreso ≈ 0,77; no es una relación causal.")

with tab_visual:
    st.header("Visualizaciones esenciales")
    st.write("Los gráficos reutilizan el análisis de la Tarea 3 y responden a los filtros activos.")
    a, b = st.columns(2)
    with a:
        fig = draw_income_box(filtered)
        st.pyplot(fig, clear_figure=True)
        plt.close(fig)
        means = filtered.groupby("Attrition")["MonthlyIncome"].mean()
        if {"No", "Yes"}.issubset(means.index):
            st.caption(
                f"Los ingresos medios son {format_number(means['No'], 0)} entre quienes permanecieron "
                f"y {format_number(means['Yes'], 0)} entre quienes salieron. Las distribuciones "
                "se superponen; esto no explica por sí solo la rotación."
            )
        else:
            st.caption("La selección solo contiene una situación laboral; no permite comparar dos grupos.")
    with b:
        fig = draw_experience_scatter(filtered)
        st.pyplot(fig, clear_figure=True)
        plt.close(fig)
        correlation = filtered[["TotalWorkingYears", "MonthlyIncome"]].corr().iloc[0, 1]
        if pd.notna(correlation):
            st.caption(
                f"Asociación positiva en la selección (r = {format_number(correlation, 2)}). "
                "La correlación describe relación, no causalidad. En la Tarea 3 completa, r ≈ 0,77."
            )
        else:
            st.caption("La selección es insuficiente para calcular una correlación interpretable.")
    with st.expander("Gráficos complementarios de la Tarea 3: nivel laboral y proporciones"):
        fig = draw_level_bars(filtered)
        st.pyplot(fig, clear_figure=True)
        plt.close(fig)
        st.caption("Los ingresos aumentan generalmente con el nivel del cargo; las diferencias requieren contexto.")
        if filtered["Attrition"].nunique() == 2:
            fig = draw_pie(filtered)
            st.pyplot(fig, clear_figure=True)
            plt.close(fig)
        else:
            st.info("No se dibuja el circular: la selección contiene una sola categoría de rotación.")
    st.caption("Nota: los gráficos de ingresos utilizan unidades del dataset, no pesos colombianos.")

with tab_explore:
    st.header("Exploración de datos")
    s1, s2, s3 = st.columns(3)
    s1.metric("Registros", format_number(len(filtered), 0))
    s2.metric("Desv. estándar de edad", format_number(filtered["Age"].std(), 2))
    s3.metric("Desv. estándar de ingreso", format_number(filtered["MonthlyIncome"].std(), 2))
    summary = filtered[["Age", "MonthlyIncome", "TotalWorkingYears"]].agg(["count", "mean", "std", "min", "max"])
    summary = summary.rename(columns={"Age": "Edad (años)", "MonthlyIncome": "Ingreso mensual", "TotalWorkingYears": "Experiencia (años)"},
        index={"count": "Conteo", "mean": "Media", "std": "Desv. estándar", "min": "Mínimo", "max": "Máximo"})
    st.dataframe(summary.round(2), use_container_width=True)
    cols = ["Age", "Attrition", "Department", "JobRole", "JobLevel", "MonthlyIncome", "TotalWorkingYears", "OverTime"]
    aliases = {"Age": "Edad (años)", "Attrition": "Situación laboral", "Department": "Área", "JobRole": "Cargo",
               "JobLevel": "Nivel laboral", "MonthlyIncome": "Ingreso mensual",
               "TotalWorkingYears": "Experiencia (años)", "OverTime": "Horas extra"}
    shown = filtered[cols].rename(columns=aliases).copy()
    shown["Situación laboral"] = shown["Situación laboral"].map({"Yes": "Salió", "No": "Permaneció"})
    shown["Área"] = shown["Área"].map(AREAS).fillna(shown["Área"])
    shown["Horas extra"] = shown["Horas extra"].map({"Yes": "Sí", "No": "No"})
    st.dataframe(shown.reset_index(drop=True), use_container_width=True, hide_index=True)
    st.caption("Conteo, promedios y desviaciones se actualizan con los filtros.")

with tab_test:
    st.header("Validación estadística: comparación de edades")
    st.write("Comparamos la edad promedio de quienes salieron y quienes permanecieron mediante la prueba t de Welch.")
    ages_no = filtered.loc[filtered["Attrition"].eq("No"), "Age"].dropna()
    ages_yes = filtered.loc[filtered["Attrition"].eq("Yes"), "Age"].dropna()
    t1, t2, t3 = st.columns(3)
    t1.metric("Permanecieron", format_number(len(ages_no), 0))
    t2.metric("Salieron", format_number(len(ages_yes), 0))
    t3.metric("Diferencia de edad media", format_number(ages_no.mean() - ages_yes.mean(), 2) + " años" if len(ages_no) and len(ages_yes) else "No disponible")
    if len(ages_no) >= 2 and len(ages_yes) >= 2 and ages_no.nunique() > 1 and ages_yes.nunique() > 1:
        t_stat, pvalue = ttest_ind(ages_no, ages_yes, equal_var=False)
        if pd.notna(pvalue):
            st.write(f"Resultado: **t = {format_number(t_stat, 3)}**, **p = {pvalue:.3g}**.")
            if pvalue < 0.05:
                st.success("Hay una diferencia de edad promedio estadísticamente detectable entre los dos grupos.")
            else:
                st.info("La selección no permite identificar una diferencia estadística clara entre los grupos.")
            st.caption("Se usa un umbral del 5%. Una diferencia estadística no demuestra causa ni importancia práctica.")
        else:
            st.warning("No es posible interpretar la prueba con los datos seleccionados.")
    else:
        st.warning("Se necesitan al menos dos edades diferentes en cada grupo. Prueba el filtro «Todos».")
    st.markdown("**Referencia de la Tarea 3, sin filtros:** 37,56 años de media entre quienes permanecieron, "
        "33,61 entre quienes salieron; t ≈ 5,828 y p ≈ 1,38 × 10⁻⁸.")
    st.caption("La prueba de esta pestaña utiliza la selección actual; la referencia histórica utiliza los 1.470 registros.")

st.divider()
st.caption("UNAD · Programación para el análisis de datos · Jorge Ayala Gómez · Tarea 4 · 2026")

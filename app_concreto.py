import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Diseño óptimo de mezclas de concreto", page_icon="🏗️", layout="wide")

# Paleta del profesor
CREMA = "#EFE8DD"
TURQUESA = "#76ABAE"
OSCURO = "#303841"
NARANJA = "#FF5722"

# =====================================================
# ESTILOS
# =====================================================
st.markdown(f"""
<style>
.stApp {{ background-color: {CREMA}; color: {OSCURO}; }}
header[data-testid="stHeader"] {{ background-color: {CREMA}; }}
section[data-testid="stSidebar"] {{ background-color: {OSCURO}; }}
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] label p,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{ color: {CREMA}; }}
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{ background-color: {CREMA}; color: {OSCURO}; }}
section[data-testid="stSidebar"] button[kind="primary"] {{ background-color: {NARANJA}; border: none; color: white; width: 100%; }}
.banner {{ background-color: {OSCURO}; border-left: 12px solid {NARANJA}; border-radius: 14px; padding: 18px 32px; margin-bottom: 20px; }}
.banner h1 {{ color: {CREMA}; margin: 0; padding: 0; font-size: 2.1rem; }}
.banner p {{ color: {TURQUESA}; margin: 6px 0 0 0; font-size: 1.05rem; }}
div[data-testid="stMetric"] {{ background-color: white; border-top: 6px solid {TURQUESA}; border-radius: 14px; padding: 18px 22px; box-shadow: 0 3px 10px rgba(0,0,0,0.08); }}
div[data-testid="stMetric"] * {{ color: {OSCURO}; }}
button[data-baseweb="tab"] p {{ color: {OSCURO}; }}
button[data-baseweb="tab"][aria-selected="true"] p {{ color: {NARANJA}; }}
.resena {{ background-color: white; border-left: 6px solid {NARANJA}; border-radius: 10px; padding: 14px 18px; color: {OSCURO}; margin: 10px 0 20px 0; }}
</style>
""", unsafe_allow_html=True)

# =====================================================
# 1. CARGAR Y LIMPIAR DATOS
# =====================================================
ruta = "https://raw.githubusercontent.com/Carles2003/DISE-O_OPTIMO_MEZCLAS/refs/heads/main/datos_concreto.csv"
df = pd.read_csv(ruta)
filas_originales = df.shape[0]
nulos = df.isnull().sum()

df.rename(columns={
    "Cemento (kg/m³)": "cemento",
    "Escoria de alto horno (kg/m³)": "escoria",
    "Ceniza volante (kg/m³)": "ceniza",
    "Agua (kg/m³)": "agua",
    "Superplastificante (kg/m³)": "superplastificante",
    "Agregado grueso (kg/m³)": "grueso",
    "Agregado fino (kg/m³)": "fino",
    "Edad (días)": "dias",
    "Resistencia a la compresión (MPa)": "resistencia"
}, inplace=True)

df.dropna(axis=0, how="all", inplace=True)
df.dropna(axis=1, how="all", inplace=True)
df["cemento"] = pd.to_numeric(df["cemento"], errors="coerce")
df["dias"] = pd.to_numeric(df["dias"], errors="coerce")
df["resistencia"] = pd.to_numeric(df["resistencia"], errors="coerce")
df.drop_duplicates(inplace=True)
df["cemento"] = df["cemento"].fillna(df["cemento"].median())
df["dias"] = df["dias"].fillna(df["dias"].median())
df["resistencia"] = df["resistencia"].fillna(df["resistencia"].median())
df["dias"] = df["dias"].astype(int)
df["agua_cemento"] = df["agua"] / df["cemento"]

# =====================================================
# 2. CATEGORÍAS (agrupar las cantidades en niveles)
# =====================================================
# columna, nombre, límites, etiquetas
grupos = [
    ("cemento", "Cemento", [0, 200, 300, 400, 600], ["Hasta 200", "200 a 300", "300 a 400", "Más de 400"]),
    ("escoria", "Escoria", [-1, 0, 100, 200, 400], ["Sin escoria", "Hasta 100", "100 a 200", "Más de 200"]),
    ("ceniza", "Ceniza volante", [-1, 0, 100, 150, 250], ["Sin ceniza", "Hasta 100", "100 a 150", "Más de 150"]),
    ("agua", "Agua", [0, 160, 180, 200, 260], ["Hasta 160", "160 a 180", "180 a 200", "Más de 200"]),
    ("superplastificante", "Superplastificante", [-1, 0, 6, 12, 40], ["Sin aditivo", "Hasta 6", "6 a 12", "Más de 12"]),
    ("grueso", "Agregado grueso", [0, 900, 1000, 1200], ["Hasta 900", "900 a 1000", "Más de 1000"]),
    ("fino", "Agregado fino", [0, 700, 800, 1100], ["Hasta 700", "700 a 800", "Más de 800"]),
    ("dias", "Edad (días)", [0, 7, 27, 28, 400], ["1 a 7", "8 a 27", "28", "Más de 28"])
]

orden = {}
for columna, nombre, limites, etiquetas in grupos:
    df[nombre] = pd.cut(df[columna], bins=limites, labels=etiquetas).astype(str)
    orden[nombre] = etiquetas

categorias = list(orden.keys())

# =====================================================
# 3. FILTROS ENCADENADOS
# =====================================================
def limpiar_filtros():
    for nombre in categorias:
        st.session_state[nombre] = []


st.sidebar.header("🔎 Filtros")
st.sidebar.caption("Cada filtro depende de los anteriores. Vacío = todos. Cantidades en kg/m³.")

filtrado = df.copy()
for nombre in categorias:
    presentes = filtrado[nombre].unique().tolist()
    opciones = [e for e in orden[nombre] if e in presentes]
    # Quita selecciones que ya no existen por un filtro anterior
    if nombre in st.session_state:
        st.session_state[nombre] = [v for v in st.session_state[nombre] if v in opciones]
    elegidos = st.sidebar.multiselect(nombre.upper(), opciones, key=nombre, placeholder="Todos")
    if elegidos:
        filtrado = filtrado[filtrado[nombre].isin(elegidos)]

st.sidebar.button("Limpiar filtros", on_click=limpiar_filtros, type="primary")

# =====================================================
# 4. ENCABEZADO, TARJETAS Y TABLA OCULTA
# =====================================================
st.markdown("""
<div class="banner">
<h1>🏗️ Diseño óptimo de mezclas de concreto</h1>
<p>Fundamentos de Programación · Carles Naudy Camacho Velandia</p>
</div>
""", unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Ensayos", filtrado.shape[0])
k2.metric("Resistencia promedio", f"{filtrado['resistencia'].mean():.1f} MPa")
k3.metric("Resistencia máxima", f"{filtrado['resistencia'].max():.1f} MPa")
k4.metric("Relación agua/cemento", f"{filtrado['agua_cemento'].mean():.2f}")

columnas_tabla = {
    "cemento": "Cemento", "escoria": "Escoria", "ceniza": "Ceniza", "agua": "Agua",
    "superplastificante": "Superplastificante", "grueso": "Grueso", "fino": "Fino",
    "dias": "Días", "resistencia": "Resistencia (MPa)", "agua_cemento": "Agua/cemento"
}

if st.toggle("📋 Mostrar tabla de datos", value=False):
    st.dataframe(filtrado[list(columnas_tabla)].rename(columns=columnas_tabla).round(2),
                 hide_index=True)


def estilo(figura, alto=420):
    figura.update_layout(
        template="plotly_white", height=alto, paper_bgcolor="white", plot_bgcolor="white",
        font_color=OSCURO, title_font_size=18, coloraxis_showscale=False,
        margin=dict(l=20, r=40, t=60, b=20)
    )
    return figura


def resena(texto):
    st.markdown(f'<div class="resena">{texto}</div>', unsafe_allow_html=True)


# =====================================================
# 5. PESTAÑAS
# =====================================================
pestanas = st.tabs(["⚡ Introducción", "🧱 Cemento", "🏭 Escoria", "🔥 Ceniza", "💧 Agua",
                    "🧪 Aditivo", "🪨 Grava", "🏖️ Arena", "📅 Edad",
                    "🔀 Análisis cruzado", "🏆 Mezcla óptima", "🧹 Limpieza"])

with pestanas[0]:
    st.subheader("¿Qué combinación de materiales hace un concreto más resistente?")
    st.write("El concreto se obtiene al mezclar cemento, agua y agregados, a veces con adiciones y aditivos. Su propiedad más importante es la **resistencia a la compresión** (MPa): la carga por unidad de área que soporta antes de fallar.")
    st.write("""
- **Cemento:** el pegante de la mezcla; reacciona con el agua y endurece.
- **Escoria y ceniza volante:** subproductos industriales que pueden reemplazar parte del cemento.
- **Agua:** activa el cemento; en exceso deja poros.
- **Superplastificante:** da fluidez usando menos agua.
- **Grava y arena:** el esqueleto y el relleno de la mezcla.
""")
    figura = px.histogram(filtrado, x="resistencia", nbins=30, title="¿Cómo se reparten las resistencias?",
                          color_discrete_sequence=[TURQUESA], labels={"resistencia": "Resistencia (MPa)"})
    figura.update_yaxes(title="Ensayos")
    st.plotly_chart(estilo(figura))
    resena(f"Con los filtros activos, la mitad de los ensayos resiste menos de <b>{filtrado['resistencia'].median():.1f} MPa</b> y la otra mitad más.")

explicaciones = {
    "Cemento": "El cemento es el principal aglomerante.",
    "Escoria": "La escoria aporta resistencia sobre todo a edades largas.",
    "Ceniza volante": "La ceniza volante reemplaza cemento y gana resistencia más lento.",
    "Agua": "El agua en exceso deja poros y debilita el concreto.",
    "Superplastificante": "El aditivo permite una mezcla manejable con menos agua.",
    "Agregado grueso": "La grava forma el esqueleto del concreto.",
    "Agregado fino": "La arena rellena los vacíos entre la grava.",
    "Edad (días)": "El concreto sigue endureciendo con el tiempo."
}

# Una pestaña por categoría: barras de resistencia promedio por nivel
for i, nombre in enumerate(categorias):
    with pestanas[i + 1]:
        resumen = filtrado.groupby(nombre).agg(
            promedio=("resistencia", "mean"),
            maxima=("resistencia", "max"),
            ensayos=("resistencia", "count")
        ).reset_index()
        figura = px.bar(
            resumen, x="promedio", y=nombre, orientation="h", color="promedio",
            color_continuous_scale=[TURQUESA, OSCURO], text="promedio",
            hover_data={"maxima": ":.1f", "ensayos": True, "promedio": ":.1f"},
            title=f"Resistencia promedio según {nombre.lower()}",
            labels={"promedio": "Resistencia promedio (MPa)", "maxima": "Máxima (MPa)", "ensayos": "Ensayos"}
        )
        figura.update_traces(texttemplate="%{text:.1f} MPa", textposition="outside", cliponaxis=False)
        figura.update_yaxes(categoryorder="array", categoryarray=orden[nombre][::-1])
        st.plotly_chart(estilo(figura))

        mejor_nivel = resumen.loc[resumen["promedio"].idxmax()]
        resena(f"{explicaciones[nombre]} En los datos filtrados, el grupo con mayor promedio es "
               f"<b>{mejor_nivel[nombre]}</b>: <b>{mejor_nivel['promedio']:.1f} MPa</b> "
               f"({int(mejor_nivel['ensayos'])} ensayos).")

# ---------- Análisis cruzado ----------
with pestanas[9]:
    st.subheader("¿Qué pasa si combino dos materiales?")
    c1, c2 = st.columns(2)
    primero = c1.selectbox("Primer material", categorias, index=0)
    segundo = c2.selectbox("Segundo material", categorias, index=3)

    if primero == segundo:
        st.info("Elige dos materiales diferentes.")
    else:
        cruce = filtrado.groupby([primero, segundo]).agg(
            promedio=("resistencia", "mean"),
            ensayos=("resistencia", "count")
        ).reset_index()
        matriz = cruce.pivot(index=primero, columns=segundo, values="promedio")
        filas = [e for e in orden[primero] if e in matriz.index]
        columnas = [e for e in orden[segundo] if e in matriz.columns]
        matriz = matriz.loc[filas, columnas]

        figura = px.imshow(matriz, text_auto=".1f", aspect="auto",
                           color_continuous_scale=[CREMA, TURQUESA, OSCURO],
                           title=f"Resistencia promedio (MPa): {primero} y {segundo}")
        st.plotly_chart(estilo(figura, 460))

        # Solo se recomiendan combinaciones con suficientes ensayos
        confiables = cruce[cruce["ensayos"] >= 5]
        if confiables.shape[0] > 0:
            gana = confiables.loc[confiables["promedio"].idxmax()]
            resena(f"La combinación más resistente (con al menos 5 ensayos) es <b>{primero}: {gana[primero]}</b> "
                   f"con <b>{segundo}: {gana[segundo]}</b>, con un promedio de <b>{gana['promedio']:.1f} MPa</b> "
                   f"en {int(gana['ensayos'])} ensayos. Las casillas vacías son combinaciones que no se ensayaron.")
        else:
            resena("Con estos filtros ninguna combinación tiene 5 ensayos o más, así que no hay base para recomendar una.")

    figura = px.scatter(filtrado, x="agua_cemento", y="resistencia", color="resistencia",
                        color_continuous_scale=[TURQUESA, NARANJA], title="Relación agua/cemento vs resistencia",
                        labels={"agua_cemento": "Agua / cemento", "resistencia": "Resistencia (MPa)"})
    st.plotly_chart(estilo(figura))
    resena("Cada punto es un ensayo. En general, mientras más agua hay por cada kilo de cemento, menor es la resistencia.")

# ---------- Mezcla óptima ----------
with pestanas[10]:
    st.subheader("Las mezclas más resistentes a 28 días")
    st.write("A los 28 días se define la resistencia de diseño del concreto, así la comparación es justa.")
    df_28 = filtrado[filtrado["dias"] == 28]

    if df_28.shape[0] == 0:
        st.info("Los filtros activos no incluyen ensayos de 28 días.")
    else:
        top = df_28.sort_values("resistencia", ascending=False).head(5).copy()
        top["mezcla"] = ["Puesto " + str(n) for n in range(1, top.shape[0] + 1)]
        figura = px.bar(top, x="resistencia", y="mezcla", orientation="h", text="resistencia",
                        color="resistencia", color_continuous_scale=[TURQUESA, NARANJA],
                        hover_data=["cemento", "escoria", "ceniza", "agua", "superplastificante"],
                        title="Top 5 de resistencia", labels={"resistencia": "Resistencia (MPa)", "mezcla": ""})
        figura.update_traces(texttemplate="%{text:.2f} MPa", textposition="outside", cliponaxis=False)
        figura.update_yaxes(autorange="reversed")
        st.plotly_chart(estilo(figura, 360))
        st.dataframe(top[list(columnas_tabla)].rename(columns=columnas_tabla).round(2),
                     hide_index=True)

        m = top.iloc[0]
        resena(f"🥇 La mejor mezcla usa <b>{m['cemento']:.0f}</b> de cemento, <b>{m['escoria']:.0f}</b> de escoria, "
               f"<b>{m['ceniza']:.0f}</b> de ceniza, <b>{m['agua']:.0f}</b> de agua y <b>{m['superplastificante']:.1f}</b> "
               f"de superplastificante (kg/m³), y alcanza <b>{m['resistencia']:.2f} MPa</b>. Es la mejor dentro de estos datos; "
               "un diseño real también considera costo, manejabilidad y durabilidad.")
    st.write("### 🙌 ¡Gracias por su atención!")

# ---------- Limpieza ----------
with pestanas[11]:
    st.subheader("Limpieza de datos")
    st.write("Se renombraron columnas, se eliminaron vacíos, se convirtieron datos a numérico, se quitaron duplicados y se dejó programado el relleno con la mediana.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Ensayos originales", filas_originales)
    c2.metric("Ensayos limpios", df.shape[0])
    c3.metric("Duplicados eliminados", filas_originales - df.shape[0])
    st.write("Datos nulos por columna en el archivo original:")
    st.dataframe(nulos.rename("Nulos"))


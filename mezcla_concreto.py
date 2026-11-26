import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import streamlit as st

# =====================================================
# 1. CARGAR DATOS
# =====================================================
ruta = "https://raw.githubusercontent.com/Carles2003/DISE-O_OPTIMO_MEZCLAS/refs/heads/main/datos_concreto.csv"
df = pd.read_csv(ruta)
filas_originales = df.shape[0]
nulos = df.isnull().sum()

# =====================================================
# 2. LIMPIEZA
# =====================================================
# Renombrar columnas (nombres más cortos)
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

# Eliminar filas o columnas completamente vacías
df.dropna(axis=0, how="all", inplace=True)  # filas = 0
df.dropna(axis=1, how="all", inplace=True)  # columnas = 1

# Convertir a numérico (los valores no válidos pasan a NaN)
df["cemento"] = pd.to_numeric(df["cemento"], errors="coerce")
df["dias"] = pd.to_numeric(df["dias"], errors="coerce")
df["resistencia"] = pd.to_numeric(df["resistencia"], errors="coerce")

# Quitar duplicados
df.drop_duplicates(inplace=True)

# Rellenar faltantes numéricos con la mediana
df["cemento"] = df["cemento"].fillna(df["cemento"].median())
df["dias"] = df["dias"].fillna(df["dias"].median())
df["resistencia"] = df["resistencia"].fillna(df["resistencia"].median())
df["dias"] = df["dias"].astype(int)

sns.set_style("whitegrid")

# Nombres con unidades para mostrar las tablas
unidades = {
    "cemento": "Cemento (kg/m³)",
    "escoria": "Escoria (kg/m³)",
    "ceniza": "Ceniza volante (kg/m³)",
    "agua": "Agua (kg/m³)",
    "superplastificante": "Superplastificante (kg/m³)",
    "grueso": "Agregado grueso (kg/m³)",
    "fino": "Agregado fino (kg/m³)",
    "dias": "Tiempo (días)",
    "resistencia": "Resistencia (MPa)",
    "total_ensayos": "Total (ensayos)",
    "resistencia_media": "Resistencia media (MPa)",
    "resistencia_max": "Resistencia máxima (MPa)"
}

# =====================================================
# 3. PORTADA
# =====================================================
st.title("🏗️ Diseño óptimo de mezclas de concreto")
st.write("**Fundamentos de Programación** · Presentado por: **Carles Naudy Camacho Velandia**")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "⚡ Introducción",
    "📋 Datos",
    "🧹 Limpieza",
    "📊 Gráficas",
    "🏆 Mezcla óptima"
])

# =====================================================
# PESTAÑA 1: INTRODUCCIÓN
# =====================================================
with tab1:
    st.header("⚡ Introducción")
    st.write("El concreto es uno de los materiales más usados en la construcción: está en cimientos, columnas, vigas, puentes y muros de contención. Se obtiene al mezclar cemento, agua y agregados, y con frecuencia adiciones y aditivos.")
    st.write("Su propiedad más importante es la **resistencia a la compresión**, es decir, la carga por unidad de área que soporta antes de fallar. Depende de las cantidades de cada componente y de los días que han pasado desde su fabricación hasta el ensayo.")

    st.subheader("❓ Pregunta del proyecto")
    st.write("¿Qué combinación de materiales permite obtener un concreto más resistente?")

    st.subheader("🎯 Objetivo")
    st.write("Analizar cómo influyen los componentes de la mezcla y los días transcurridos hasta el ensayo en la resistencia a la compresión, para encontrar una mezcla de concreto óptima.")

    st.subheader("🧱 Componentes de la mezcla (kg por metro cúbico)")
    st.write("""
- **Cemento:** es el pegante de la mezcla. Reacciona con el agua y endurece.
- **Escoria de alto horno:** subproducto de la fabricación del hierro. Puede reemplazar parte del cemento.
- **Ceniza volante:** residuo de la quema de carbón. También puede reemplazar parte del cemento.
- **Agua:** activa el cemento. En exceso deja poros y reduce la resistencia.
- **Superplastificante:** aditivo que da fluidez a la mezcla usando menos agua.
- **Agregado grueso:** grava o piedra triturada.
- **Agregado fino:** arena.
""")

# =====================================================
# PESTAÑA 2: DATOS
# =====================================================
with tab2:
    st.header("📋 Datos del proyecto")
    st.write("Los datos provienen de ensayos de laboratorio de concreto y están guardados en un archivo CSV publicado en GitHub.")
    st.write("El archivo tiene **", filas_originales, "ensayos** y **", df.shape[1], "variables**.")

    st.subheader("Primeras filas")
    st.write(df.head().rename(columns=unidades))

    st.subheader("Estadística descriptiva")
    st.write(df.describe().round(1).rename(columns=unidades))
    st.write("**count** = cantidad de datos (número de ensayos; las demás filas usan la unidad de cada columna), **mean** = promedio, **std** = desviación estándar, **min** = mínimo, **50%** = mediana y **max** = máximo.")

    st.subheader("Consulta: ensayos con resistencia entre 30 y 40 MPa")
    st.write(df[df["resistencia"].between(30, 40)].rename(columns=unidades))

# =====================================================
# PESTAÑA 3: LIMPIEZA
# =====================================================
with tab3:
    st.header("🧹 Limpieza de datos")
    st.write("Antes de analizar, se revisa que los datos estén completos y sin repeticiones.")
    st.write("""
1. Se renombraron las columnas con nombres más cortos.
2. Se eliminaron filas y columnas completamente vacías.
3. Se convirtieron a numérico las columnas de cemento, días y resistencia.
4. Se quitaron los ensayos duplicados.
5. Se dejó programado el relleno de faltantes con la mediana.
""")

    st.subheader("Datos nulos en el archivo original")
    st.write("Cantidad de datos nulos (unidades: datos) en cada columna:")
    st.write(nulos)
    st.write("El archivo **no tiene datos nulos**, así que no fue necesario reemplazar ningún valor.")

    st.subheader("Duplicados")
    st.write("Ensayos originales:", filas_originales)
    st.write("Ensayos después de la limpieza:", df.shape[0])
    st.write("Ensayos repetidos que se eliminaron:", filas_originales - df.shape[0])

# =====================================================
# PESTAÑA 4: GRÁFICAS
# =====================================================
with tab4:
    st.header("📊 Análisis gráfico")
    g1, g2, g3, g4, g5 = st.tabs(["Distribución", "Boxplot", "Ensayos por días", "Materiales", "Evolución"])

    # --- Histograma ---
    with g1:
        st.subheader("¿Cómo se reparten las resistencias?")
        plt.figure(figsize=(10, 5))
        sns.histplot(df["resistencia"], kde=True, color="#62109F", alpha=0.7)
        plt.title("Distribución de la resistencia a la compresión", fontsize=15, weight="bold")
        plt.xlabel("Resistencia (MPa)")
        plt.ylabel("Frecuencia")
        plt.tight_layout()
        st.write(plt.gcf())
        plt.close()
        st.write("Media:", round(df["resistencia"].mean(), 2), "MPa")
        st.write("Mediana:", round(df["resistencia"].median(), 2), "MPa")
        st.write("**¿Qué muestra?** Cuántos ensayos caen en cada rango de resistencia; entre más alta la barra, más ensayos. **¿Qué se ve?** Lo más común es una resistencia entre 25 y 45 MPa, y muy pocas mezclas son muy resistentes. El promedio es 35,25 MPa y el valor del centro (mediana) es 33,8 MPa.")

    # --- Boxplot ---
    with g2:
        st.subheader("Rango y valores atípicos")
        plt.figure(figsize=(10, 3.5))
        sns.boxplot(x=df["resistencia"], color="#9B59B6")
        plt.title("Boxplot de la resistencia", fontsize=15, weight="bold")
        plt.xlabel("Resistencia (MPa)")
        plt.tight_layout()
        st.write(plt.gcf())
        plt.close()
        st.write("**¿Qué muestra?** Un resumen de todas las resistencias. La caja contiene la mitad central de los datos y la línea del medio es la mediana. **¿Qué se ve?** Esa mitad está entre 23,5 y 44,9 MPa. Los círculos de la derecha son mezclas con resistencias inusualmente altas; se conservan porque son las que nos interesan.")

    # --- Barras ---
    with g3:
        st.subheader("¿A cuántos días se hicieron los ensayos?")
        conteo_dias = df["dias"].value_counts().sort_index()
        etiquetas = conteo_dias.index.astype(str).tolist()
        valores = conteo_dias.values.tolist()

        plt.figure(figsize=(10, 5))
        barras = plt.bar(etiquetas, valores, width=0.6, color="#132440",
                         edgecolor="#16476A", linewidth=1.5, alpha=0.85, zorder=3)
        for barra in barras:
            altura = barra.get_height()
            plt.text(barra.get_x() + barra.get_width()/2., altura + 2,
                     f"{int(altura)}", ha="center", va="bottom", fontsize=10, weight="bold")
        plt.title("Cantidad de ensayos por días", fontsize=15, weight="bold", pad=20)
        plt.xlabel("Días")
        plt.ylabel("Cantidad de ensayos")
        plt.grid(False, axis="x")
        plt.ylim(0, max(valores) + 30)
        plt.tight_layout()
        st.write(plt.gcf())
        plt.close()
        st.write("**¿Qué muestra?** Cuántos ensayos se hicieron según los días transcurridos. **¿Qué se ve?** La mayoría se hizo a los 28 días (419). A 1 y 120 días hay muy pocos, así que de esos plazos se puede concluir poco.")

    # --- Dispersión ---
    with g4:
        st.subheader("Cemento vs resistencia")
        plt.figure(figsize=(10, 5))
        plt.scatter(df["cemento"], df["resistencia"], color="#132440", marker="d", alpha=0.6)
        plt.title("Cemento vs resistencia a la compresión", fontsize=15, weight="bold")
        plt.xlabel("Cemento (kg/m³)")
        plt.ylabel("Resistencia (MPa)")
        plt.tight_layout()
        st.write(plt.gcf())
        plt.close()
        st.write("**¿Qué muestra?** Cada punto es un ensayo: hacia la derecha hay más cemento y hacia arriba más resistencia. **¿Qué se ve?** En general, con más cemento el concreto es más resistente. Como los puntos están regados, el cemento no es lo único que influye.")

        st.subheader("Agua vs resistencia")
        plt.figure(figsize=(10, 5))
        plt.scatter(df["agua"], df["resistencia"], color="#2980B9", marker="o", alpha=0.6)
        plt.title("Agua vs resistencia a la compresión", fontsize=15, weight="bold")
        plt.xlabel("Agua (kg/m³)")
        plt.ylabel("Resistencia (MPa)")
        plt.tight_layout()
        st.write(plt.gcf())
        plt.close()
        st.write("**¿Qué muestra?** La relación entre la cantidad de agua y la resistencia. **¿Qué se ve?** En general, entre más agua, menos resistencia. El exceso de agua deja huecos pequeños en el concreto y lo debilita.")

        st.subheader("Superplastificante vs resistencia")
        plt.figure(figsize=(10, 5))
        plt.scatter(df["superplastificante"], df["resistencia"], color="#16A085", marker="s", alpha=0.6)
        plt.title("Superplastificante vs resistencia a la compresión", fontsize=15, weight="bold")
        plt.xlabel("Superplastificante (kg/m³)")
        plt.ylabel("Resistencia (MPa)")
        plt.tight_layout()
        st.write(plt.gcf())
        plt.close()
        st.write("**¿Qué muestra?** La relación entre el aditivo superplastificante y la resistencia. Este aditivo permite que la mezcla sea manejable con menos agua. **¿Qué se ve?** Las mezclas que lo usan tienden a ser más resistentes, pero echar más no siempre mejora el resultado.")

    # --- Líneas ---
    with g5:
        st.subheader("Resistencia media según los días")
        resultado = df.groupby("dias").agg(
            total_ensayos=("resistencia", "count"),
            resistencia_media=("resistencia", "mean"),
            resistencia_max=("resistencia", "max")
        ).reset_index()

        plt.figure(figsize=(10, 5))
        plt.plot(resultado["dias"], resultado["resistencia_media"], marker="o",
                 color="#C0392B", linewidth=2)
        plt.title("Resistencia media del concreto según los días", fontsize=15, weight="bold")
        plt.xlabel("Días")
        plt.ylabel("Resistencia media (MPa)")
        plt.tight_layout()
        st.write(plt.gcf())
        plt.close()
        st.write(resultado.round(2).rename(columns=unidades))
        st.write("**¿Qué muestra?** El promedio de resistencia en cada plazo de ensayo. **¿Qué se ve?** El concreto gana mucha resistencia en los primeros días. Las subidas y bajadas posteriores se deben a que no se ensayaron las mismas mezclas en cada plazo, no a que el concreto se debilite.")

# =====================================================
# PESTAÑA 5: MEZCLA ÓPTIMA
# =====================================================
with tab5:
    st.header("🏆 Mezcla óptima a 28 días")
    st.write("Para comparar en igualdad de condiciones, se filtran los ensayos de 28 días y se ordenan de mayor a menor resistencia.")

    st.subheader("📅 ¿Por qué a los 28 días?")
    st.write("""
- **Es la referencia de diseño:** en Colombia, la norma NSR-10 establece que la resistencia especificada del concreto (f'c) se basa en ensayos a 28 días, salvo que se indique otro plazo.
- **El concreto ya ha desarrollado gran parte de su resistencia:** gana resistencia rápidamente al principio y después lo hace más despacio.
- **La comparación es justa:** una mezcla de 3 días no se puede comparar con una de 90 días, porque han tenido distinto tiempo para endurecer.
- **Hay más datos:** 419 ensayos se hicieron a los 28 días, más que en cualquier otro plazo.
""")
    st.write("Esto no significa que el concreto deje de ganar resistencia a los 28 días. En estos datos, el valor más alto (82,60 MPa) se midió a los 91 días.")

    df_28 = df[df["dias"] == 28]
    mejores = df_28.sort_values("resistencia", ascending=False)

    st.subheader("Las 5 mezclas más resistentes")
    st.write(mejores.head(5).round(2).rename(columns=unidades))

    st.subheader("🥇 Mejor mezcla encontrada")
    st.write("""
| Componente | Cantidad |
|---|---|
| Cemento | 315 kg/m³ |
| Escoria de alto horno | 137 kg/m³ |
| Ceniza volante | 0 kg/m³ |
| Agua | 145 kg/m³ |
| Superplastificante | 5,9 kg/m³ |
| Agregado grueso | 1130 kg/m³ |
| Agregado fino | 745 kg/m³ |
| **Resistencia a 28 días** | **81,75 MPa** |
""")
    st.write("Esta mezcla supera a otras con mucho más cemento (por ejemplo, la segunda usa 540 kg/m³ y llega a 79,99 MPa). Combina poca agua, escoria y superplastificante.")
    st.write("⚠️ **Alcance:** es la mezcla más resistente *dentro de estos datos*. Un diseño real también debe considerar costo, manejabilidad, durabilidad y ensayos con los materiales de la obra.")

    st.subheader("✅ Conclusiones")
    st.write("""
1. La mitad central de los ensayos tiene resistencias entre 23,5 y 44,9 MPa.
2. Más cemento tiende a dar más resistencia, pero no es el único factor.
3. El exceso de agua tiende a reducir la resistencia.
4. El tiempo de endurecimiento es determinante, sobre todo en los primeros días.
5. A 28 días, la mejor mezcla del conjunto alcanzó **81,75 MPa** con 315 kg/m³ de cemento.
""")
    st.write("### 🙌 ¡Gracias por su atención!")
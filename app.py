# Proyecto final Solemne II
# App web realizada con Streamlit que analiza el tráfico aéreo de Chile

# Fuente de datos: portal de datos abiertos del gobierno de Chile (datos.gob.cl)
# Página: https://datos.gob.cl/dataset/trafico-aereo

# Los datos se obtienen con una consulta GET a la API de datos.gob.cl
# usando la librería requests, se procesan con pandas y se grafican con matplotlib.

# Para ejecutar la aplicación escribir en la terminal:
# python -m streamlit run app.py

import json
import requests
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st


# Datos de la API

# Dirección de la API de datos.gob.cl para consultar los datos de un recurso
URL_API = "https://datos.gob.cl/api/3/action/datastore_search"

# Identificador del recurso "Tráfico Aéreo Mensual" en datos.gob.cl
ID_RECURSO = "23a54a1b-6234-4bfb-b45b-84fa147dc2ec"

# Años disponibles en el recurso
anios = [2026, 2025, 2024, 2023, 2022]

# Nombres de los meses para mostrar en los gráficos
meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun",
         "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


# st.cache_data guarda el resultado de la consulta para no llamar a la API
# cada vez que el usuario cambia un filtro (la app queda más rápida)
@st.cache_data(ttl=3600)
def InfoApi(anio):
    # Parámetros de la consulta: recurso, cantidad máxima de filas y filtro por año
    # el filtro se envía en formato JSON, por eso se usa json.dumps
    parametros = {
        "resource_id": ID_RECURSO,
        "limit": 32000,
        "filters": json.dumps({"Ano": str(anio)}),
    }

    # Realizar la solicitud GET a la API
    try:
        response = requests.get(URL_API, params=parametros, timeout=30)
    except requests.exceptions.RequestException:
        return None

    # Verificar si la solicitud fue exitosa
    if response.status_code != 200:
        return None

    # Convertir la respuesta a un diccionario Python
    data = response.json()

    # Verificar que la API respondió bien y que hay datos para ese año
    if not data.get("success") or len(data["result"]["records"]) == 0:
        return None

    # Retornar solo la lista de registros
    return data["result"]["records"]


def CrearDataFrame(registros):
    # Crear un DataFrame a partir de la lista de registros
    df = pd.DataFrame(registros)

    # Quedarse solo con las columnas que se van a usar y cambiarles el nombre
    columnas = {
        "Ano": "anio",
        "Mes": "mes",
        "Grupo": "aerolinea",
        "ORIG_1_N": "origen",
        "DEST_1_N": "destino",
        "ORIG_1_PAIS": "pais_origen",
        "DEST_1_PAIS": "pais_destino",
        "OPER_2": "operacion",
        "NAC": "tipo_vuelo",
        "PASAJEROS": "pasajeros",
        "CARGA (Ton)": "carga_ton",
        "Distancia": "distancia_km",
    }
    df = df[list(columnas.keys())].rename(columns=columnas)

    # La API entrega todos los valores como texto, se convierten a número
    for col in ["anio", "mes", "pasajeros", "carga_ton", "distancia_km"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["anio"] = df["anio"].astype(int)
    df["mes"] = df["mes"].astype(int)

    # Nueva columna con la ruta, por ejemplo "SANTIAGO - LIMA"
    df["ruta"] = df["origen"] + " - " + df["destino"]

    # Nueva columna con el país extranjero del vuelo (el que no es Chile)
    df["pais_extranjero"] = df["pais_destino"].where(df["pais_origen"] == "CHILE",
                                                     df["pais_origen"])
    return df


def Formatear(numero):
    # Muestra los números con punto de miles, por ejemplo 1.234.567
    return f"{numero:,.0f}".replace(",", ".")


def PasajerosPorMes(df):
    # Suma los pasajeros de cada mes y deja los 12 meses aunque falte alguno
    return df.groupby("mes")["pasajeros"].sum().reindex(range(1, 13))



# Configuración de la página
st.set_page_config(page_title="Tráfico aéreo en Chile", layout="wide")

st.title("Tráfico aéreo en Chile")
st.write("Análisis de pasajeros y carga transportados en vuelos nacionales e "
         "internacionales, con datos de la **Junta de Aeronáutica Civil** obtenidos "
         "desde la API de **datos.gob.cl**.")


# Barra lateral: filtros que elige el usuario
st.sidebar.header("Filtros")

anio = st.sidebar.selectbox("Año", anios, index=1)

# Consultar la API con el año elegido
with st.spinner("Consultando la API de datos.gob.cl..."):
    registros = InfoApi(anio)

if registros is None:
    st.error("No se pudieron obtener datos de la API para el año seleccionado. "
             "Revisa tu conexión a internet o intenta con otro año.")
    st.stop()

df = CrearDataFrame(registros)

tipo = st.sidebar.radio("Tipo de vuelo", ["Todos", "Nacional", "Internacional"])

rango_meses = st.sidebar.slider("Meses", 1, 12, (1, 12),
                                help="Elige el rango de meses a analizar")

lista_aerolineas = sorted(df["aerolinea"].unique())
aerolineas = st.sidebar.multiselect("Aerolíneas", lista_aerolineas,
                                    placeholder="Todas las aerolíneas",
                                    help="Si no eliges ninguna se muestran todas")

st.sidebar.markdown("---")
st.sidebar.caption("Fuente: [datos.gob.cl - Tráfico Aéreo]"
                   "(https://datos.gob.cl/dataset/trafico-aereo)")


# Aplicar los filtros al DataFrame
if tipo != "Todos":
    df = df[df["tipo_vuelo"] == tipo.upper()]

df = df[(df["mes"] >= rango_meses[0]) & (df["mes"] <= rango_meses[1])]

if len(aerolineas) > 0:
    df = df[df["aerolinea"].isin(aerolineas)]

if len(df) == 0:
    st.warning("No hay datos con los filtros seleccionados. Prueba cambiando los filtros.")
    st.stop()

texto_meses = f"{meses[rango_meses[0] - 1]} a {meses[rango_meses[1] - 1]}"
st.caption(f"Mostrando: año **{anio}** · vuelos **{tipo.lower()}** · meses **{texto_meses}** · "
           f"{Formatear(len(df))} registros")

# Pestañas con las distintas vistas de los datos
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Resumen", "Evolución mensual", "Aerolíneas", "Rutas y destinos", "Datos"])


# Pestaña 1: Resumen

with tab1:
    total_pasajeros = df["pasajeros"].sum()
    total_carga = df["carga_ton"].sum()
    pasajeros_mes = PasajerosPorMes(df)
    mes_top = int(pasajeros_mes.idxmax())
    ranking = df.groupby("aerolinea")["pasajeros"].sum().sort_values(ascending=False)
    aerolinea_top = ranking.index[0]
    participacion_top = ranking.iloc[0] / total_pasajeros * 100 if total_pasajeros > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Pasajeros transportados", Formatear(total_pasajeros))
    col2.metric("Carga transportada (ton)", Formatear(total_carga))
    col3.metric("Mes con más pasajeros", meses[mes_top - 1],
                help=f"{Formatear(pasajeros_mes.max())} pasajeros")
    col4.metric("Aerolínea líder", aerolinea_top,
                help=f"{participacion_top:.1f} % de los pasajeros")

    col_a, col_b = st.columns(2)

    # Gráfico de torta: pasajeros nacionales vs internacionales
    with col_a:
        st.markdown("##### Pasajeros por tipo de vuelo")
        por_tipo = df.groupby("tipo_vuelo")["pasajeros"].sum()
        fig, ax = plt.subplots(figsize=(5, 4))
        ax.pie(por_tipo.values, labels=por_tipo.index, autopct="%1.1f%%",
               colors=["#1f77b4", "#ff7f0e"], startangle=90)
        ax.axis("equal")
        st.pyplot(fig)

    # Gráfico de barras: pasajeros que llegan vs salen
    with col_b:
        st.markdown("##### Pasajeros que llegan y salen")
        por_operacion = df.groupby("operacion")["pasajeros"].sum()
        fig, ax = plt.subplots(figsize=(5, 4))
        ax.bar(por_operacion.index, por_operacion.values, color=["#2ca02c", "#d62728"])
        ax.set_ylabel("Pasajeros")
        ax.yaxis.set_major_formatter(lambda x, pos: Formatear(x))
        ax.grid(axis="y", alpha=0.3)
        st.pyplot(fig)

    # Conclusiones automáticas con los datos filtrados
    st.markdown("##### Principales hallazgos")
    st.write(f"- En el período seleccionado se transportaron **{Formatear(total_pasajeros)} "
             f"pasajeros** y **{Formatear(total_carga)} toneladas** de carga.")
    st.write(f"- El mes con más pasajeros fue **{meses[mes_top - 1]}**, con "
             f"{Formatear(pasajeros_mes.max())} pasajeros.")
    st.write(f"- **{aerolinea_top}** fue la aerolínea con más pasajeros, con el "
             f"**{participacion_top:.1f} %** del total.")
    if len(por_tipo) == 2:
        pct_nacional = por_tipo.get("NACIONAL", 0) / total_pasajeros * 100
        st.write(f"- El **{pct_nacional:.1f} %** de los pasajeros viajó en vuelos nacionales "
                 f"y el **{100 - pct_nacional:.1f} %** en vuelos internacionales.")


# Pestaña 2: Evolución mensual
with tab2:
    variable = st.radio("¿Qué quieres graficar?", ["Pasajeros", "Carga (ton)"], horizontal=True)
    columna = "pasajeros" if variable == "Pasajeros" else "carga_ton"

    comparar = st.checkbox("Comparar con el año anterior",
                           help="Vuelve a consultar la API con el año anterior")

    fig, ax = plt.subplots(figsize=(10, 5))

    # Línea del año seleccionado
    por_mes = df.groupby("mes")[columna].sum().reindex(range(1, 13))
    ax.plot(meses, por_mes.values, marker="o", linewidth=2, label=str(anio))

    # Línea del año anterior (misma consulta a la API con otro año)
    if comparar:
        registros_ant = InfoApi(anio - 1)
        if registros_ant is None:
            st.info(f"No hay datos del año {anio - 1} en la API.")
        else:
            df_ant = CrearDataFrame(registros_ant)
            # Se aplican los mismos filtros al año anterior
            if tipo != "Todos":
                df_ant = df_ant[df_ant["tipo_vuelo"] == tipo.upper()]
            df_ant = df_ant[(df_ant["mes"] >= rango_meses[0]) & (df_ant["mes"] <= rango_meses[1])]
            if len(aerolineas) > 0:
                df_ant = df_ant[df_ant["aerolinea"].isin(aerolineas)]
            por_mes_ant = df_ant.groupby("mes")[columna].sum().reindex(range(1, 13))
            ax.plot(meses, por_mes_ant.values, marker="o", linestyle="--", color="gray",
                    label=str(anio - 1))

            # Variación porcentual entre los dos años
            total_actual = por_mes.sum()
            total_anterior = por_mes_ant.sum()
            if total_anterior > 0:
                variacion = (total_actual - total_anterior) / total_anterior * 100
                st.metric(f"Variación {anio} vs {anio - 1}", f"{variacion:+.1f} %",
                          help="Compara solo los meses seleccionados")

    ax.set_title(f"{variable} por mes - {anio}")
    ax.set_xlabel("Mes")
    ax.set_ylabel(variable)
    ax.yaxis.set_major_formatter(lambda x, pos: Formatear(x))
    ax.grid(True, alpha=0.3)
    ax.legend()
    st.pyplot(fig)

    # Separar nacionales e internacionales en un gráfico de barras apiladas
    if tipo == "Todos":
        st.markdown("##### Nacionales e internacionales por mes")
        tabla = df.pivot_table(index="mes", columns="tipo_vuelo", values=columna,
                               aggfunc="sum").reindex(range(1, 13)).fillna(0)
        fig, ax = plt.subplots(figsize=(10, 4))
        abajo = [0] * 12
        for tipo_vuelo, color in [("NACIONAL", "#1f77b4"), ("INTERNACIONAL", "#ff7f0e")]:
            if tipo_vuelo in tabla.columns:
                ax.bar(meses, tabla[tipo_vuelo], bottom=abajo, label=tipo_vuelo, color=color)
                abajo = [a + b for a, b in zip(abajo, tabla[tipo_vuelo])]
        ax.set_ylabel(variable)
        ax.yaxis.set_major_formatter(lambda x, pos: Formatear(x))
        ax.grid(axis="y", alpha=0.3)
        ax.legend()
        st.pyplot(fig)


# Pestaña 3: Aerolíneas
with tab3:
    cantidad = st.slider("Cantidad de aerolíneas a mostrar", 3, 20, 10)

    ranking = df.groupby("aerolinea")["pasajeros"].sum().sort_values(ascending=False)
    top = ranking.head(cantidad)

    # Gráfico de barras horizontales (la más grande queda arriba)
    fig, ax = plt.subplots(figsize=(10, 0.45 * len(top) + 1))
    ax.barh(top.index[::-1], top.values[::-1], color="#1f77b4")
    ax.set_title(f"Top {len(top)} aerolíneas por pasajeros - {anio}")
    ax.set_xlabel("Pasajeros")
    ax.xaxis.set_major_formatter(lambda x, pos: Formatear(x))
    ax.locator_params(axis="x", nbins=4)
    ax.grid(axis="x", alpha=0.3)
    st.pyplot(fig)

    # Tabla con la participación de mercado de cada aerolínea
    tabla = pd.DataFrame({
        "Pasajeros": top.values,
        "Participación (%)": (top.values / ranking.sum() * 100).round(2),
        "Carga (ton)": df.groupby("aerolinea")["carga_ton"].sum()[top.index].round(1).values,
    }, index=top.index)
    tabla.index.name = "Aerolínea"
    st.dataframe(tabla, width="stretch")


# Pestaña 4: Rutas y destinos
with tab4:
    col_a, col_b = st.columns(2)

    # Rutas con más pasajeros
    with col_a:
        st.markdown("##### Rutas con más pasajeros")
        n_rutas = st.slider("Cantidad de rutas", 5, 20, 10)
        rutas = df.groupby("ruta")["pasajeros"].sum().sort_values(ascending=False).head(n_rutas)
        fig, ax = plt.subplots(figsize=(6, 0.45 * len(rutas) + 1))
        ax.barh(rutas.index[::-1], rutas.values[::-1], color="#2ca02c")
        ax.set_xlabel("Pasajeros")
        ax.xaxis.set_major_formatter(lambda x, pos: Formatear(x))
        ax.locator_params(axis="x", nbins=4)
        ax.grid(axis="x", alpha=0.3)
        st.pyplot(fig)

    # Países con más pasajeros (solo vuelos internacionales)
    with col_b:
        st.markdown("##### Países con más pasajeros (vuelos internacionales)")
        df_inter = df[df["tipo_vuelo"] == "INTERNACIONAL"]
        if len(df_inter) == 0:
            st.info("No hay vuelos internacionales con los filtros seleccionados.")
        else:
            n_paises = st.slider("Cantidad de países", 5, 20, 10)
            paises = (df_inter.groupby("pais_extranjero")["pasajeros"].sum()
                      .sort_values(ascending=False).head(n_paises))
            fig, ax = plt.subplots(figsize=(6, 0.45 * len(paises) + 1))
            ax.barh(paises.index[::-1], paises.values[::-1], color="#9467bd")
            ax.set_xlabel("Pasajeros")
            ax.xaxis.set_major_formatter(lambda x, pos: Formatear(x))
            ax.locator_params(axis="x", nbins=4)
            ax.grid(axis="x", alpha=0.3)
            st.pyplot(fig)

    # Buscar una ciudad específica
    st.markdown("##### Buscar una ciudad")
    ciudades = sorted(set(df["origen"]) | set(df["destino"]))
    ciudad = st.selectbox("Ciudad", ciudades,
                          index=ciudades.index("SANTIAGO") if "SANTIAGO" in ciudades else 0)
    df_ciudad = df[(df["origen"] == ciudad) | (df["destino"] == ciudad)]
    salen = df_ciudad[df_ciudad["origen"] == ciudad]["pasajeros"].sum()
    llegan = df_ciudad[df_ciudad["destino"] == ciudad]["pasajeros"].sum()
    c1, c2, c3 = st.columns(3)
    c1.metric(f"Pasajeros que salen de {ciudad}", Formatear(salen))
    c2.metric(f"Pasajeros que llegan a {ciudad}", Formatear(llegan))
    c3.metric("Rutas distintas", df_ciudad["ruta"].nunique())


# Pestaña 5: Datos
with tab5:
    st.markdown("##### Datos filtrados")
    st.dataframe(df.sort_values(["mes", "pasajeros"], ascending=[True, False]),
                 width="stretch", hide_index=True)

    # Botón para descargar los datos en un archivo CSV
    st.download_button("Descargar datos en CSV", df.to_csv(index=False).encode("utf-8"),
                       file_name=f"trafico_aereo_{anio}.csv", mime="text/csv")

    # Mostrar cómo se hizo la consulta GET a la API
    with st.expander("Ver la consulta a la API"):
        st.write("URL de la API:")
        st.code(URL_API)
        st.write("Parámetros enviados en la consulta GET:")
        st.code(json.dumps({"resource_id": ID_RECURSO, "limit": 32000,
                            "filters": {"Ano": str(anio)}}, indent=4))
        st.write("Primer registro de la respuesta (formato JSON):")
        st.code(json.dumps(registros[0], indent=4, ensure_ascii=False))

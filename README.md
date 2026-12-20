# Tráfico aéreo en Chile — Proyecto final Taller de Programación II (Solemne II)

Aplicación web realizada en Python con Streamlit que analiza los pasajeros y la carga
transportados en vuelos nacionales e internacionales en Chile.

## Aplicación en línea
https://trafico-aereo-chile.streamlit.app

## Fuente de datos

- Portal: datos.gob.cl (datos abiertos del gobierno de Chile)
- Conjunto de datos: **Tráfico Aéreo** — Junta de Aeronáutica Civil (JAC)
- Recurso: **Tráfico Aéreo Mensual** (datos desde 2022)
- Página: https://datos.gob.cl/dataset/trafico-aereo

Los datos se obtienen con una consulta **GET** a la API de datos.gob.cl:

```
https://datos.gob.cl/api/3/action/datastore_search
  ?resource_id=23a54a1b-6234-4bfb-b45b-84fa147dc2ec
  &limit=32000
  &filters={"Ano": "2025"}
```

## Librerías usadas

requests, json, pandas, matplotlib y streamlit.

## Qué hace la aplicación

**Filtros (barra lateral):** año, tipo de vuelo (nacional o internacional), rango de meses y aerolíneas.

**Pestañas:**
- **Resumen:** total de pasajeros y carga, mes con más pasajeros, aerolínea líder,
  gráfico de torta nacional vs. internacional, pasajeros que llegan y salen, y hallazgos principales.
- **Evolución mensual:** pasajeros o carga por mes, comparación con el año anterior y barras
  apiladas de vuelos nacionales e internacionales.
- **Aerolíneas:** ranking de aerolíneas por pasajeros y su participación de mercado.
- **Rutas y destinos:** rutas con más pasajeros, países con más pasajeros y búsqueda por ciudad.
- **Datos:** tabla con los datos filtrados, descarga en CSV y detalle de la consulta a la API.

## Cómo ejecutar la aplicación en el computador

1. Abrir una terminal (cmd) en la carpeta del proyecto.
2. Instalar las librerías:
   ```
   python -m pip install -r requirements.txt
   ```
3. Ejecutar la aplicación:
   ```
   python -m streamlit run app.py
   ```
4. Se abre en el navegador en http://localhost:8501

## Cómo publicamos la aplicación en internet (Streamlit Community Cloud)

1. Creamos una cuenta en https://github.com y un repositorio nuevo (público).
2. Subimos al repositorio los archivos `app.py` y `requirements.txt`.
3. Entrarmos a https://share.streamlit.io e iniciar sesión con la cuenta de GitHub.
4. Presionamos **Create app**, elegir el repositorio, la rama `main` y el archivo `app.py`.
5. Presionamos **Deploy**. Después de unos minutos la app queda publicada con un enlace
   del tipo `https://trafico-aereo-chile.streamlit.app`.

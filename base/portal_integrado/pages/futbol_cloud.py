import sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "radar_v174"

if str(MODULE) not in sys.path:
    sys.path.insert(0, str(MODULE))

from modelo_poisson_v17 import probabilidad_poisson_al_menos

st.title("Radar Futbol - Poisson")

st.warning(
    "Simulacion experimental con parametros manuales. "
    "No utiliza estadisticas actuales de los equipos."
)

liga = st.selectbox(
    "Liga",
    ["Premier League", "LaLiga", "Bundesliga"]
)

with st.form("poisson_cloud"):
    a, b = st.columns(2)

    with a:
        local = st.text_input("Equipo local", "Local")
        gl = st.number_input(
            "Lambda goles local", 0.0, 10.0, 1.5
        )

    with b:
        visitante = st.text_input(
            "Equipo visitante", "Visitante"
        )
        gv = st.number_input(
            "Lambda goles visitante", 0.0, 10.0, 1.0
        )

    run = st.form_submit_button("Calcular escenario")

if run:
    st.subheader(f"{local} vs {visitante}")
    st.caption(liga + " | Supuestos manuales")

    rows = []

    for k in range(1, 6):
        rows.append({
            "Goles totales al menos": k,
            "Probabilidad": (
                f"{probabilidad_poisson_al_menos(gl+gv,k):.2%}"
            )
        })

    st.dataframe(rows, hide_index=True)

    st.metric(
        "Local marca al menos un gol",
        f"{probabilidad_poisson_al_menos(gl,1):.2%}"
    )

    st.metric(
        "Visitante marca al menos un gol",
        f"{probabilidad_poisson_al_menos(gv,1):.2%}"
    )

    st.caption(
        "Supuesto: goles independientes con distribucion Poisson."
    )

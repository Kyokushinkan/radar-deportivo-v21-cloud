
import sys
import json
import sqlite3
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parents[2] / "radar_v21"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from radar_live import (
    comparador_motores_live,
    motor_bayes_live,
    motor_tiebreak_live
)

st.title("Radar LIVE V2.1")
st.caption("ATP / WTA - Laboratorio de inteligencia deportiva")
st.warning(
    "Modelos experimentales. Validacion predictiva real "
    "pendiente. Captura manual, sin conexion API."
)

singles, bayes = st.tabs(["Singles LIVE", "Bayes LIVE"])

with singles:
    st.subheader("Markov y Monte Carlo LIVE")

    with st.form("v21_singles"):
        a, b = st.columns(2)

        with a:
            pa = st.number_input(
                "Probabilidad de punto al saque A (%)",
                1.0, 99.0, 50.0
            )
            sa = st.number_input("Sets A", 0, 2, 0)
            ga = st.number_input("Games A", 0, 6, 0)
            pta = st.text_input("Puntos A", "0")

        with b:
            pb = st.number_input(
                "Probabilidad de punto al saque B (%)",
                1.0, 99.0, 50.0
            )
            sb = st.number_input("Sets B", 0, 2, 0)
            gb = st.number_input("Games B", 0, 6, 0)
            ptb = st.text_input("Puntos B", "0")

        server = st.selectbox("Servidor actual", ["A", "B"])
        best = st.selectbox("Mejor de", [3, 5])
        first = st.selectbox(
            "Primer servidor del tie-break",
            ["No aplica", "A", "B"]
        )
        target = st.selectbox(
            "Tie-break decisivo", [7, 10]
        )
        n = st.selectbox(
            "Simulaciones", [1000, 4000, 10000]
        )
        submitted = st.form_submit_button(
            "Ejecutar motores"
        )

    if submitted:
        state = {
            "sets_a": sa,
            "sets_b": sb,
            "games_a": ga,
            "games_b": gb,
            "puntos_a": pta,
            "puntos_b": ptb,
            "servidor": server,
            "mejor_de": best,
            "tiebreak_decisivo": target
        }

        if first != "No aplica":
            state["primer_servidor_tb"] = first

        try:
            result = comparador_motores_live(
                pa/100, pb/100, state, n=n
            )

            m = result["markov"]
            mc = result["montecarlo"]

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Markov A",
                f"{m['probabilidad_a']:.2%}"
            )
            c2.metric(
                "Monte Carlo A",
                f"{mc['probabilidad_a']:.2%}"
            )
            c3.metric(
                "Diferencia",
                f"{result['delta_pp']:.2f} pp"
            )

            st.metric(
                "Set actual A - Markov",
                f"{m['probabilidad_set_a']:.2%}"
            )

            st.json(result)

        except (ValueError, TypeError, RuntimeError) as e:
            st.error(str(e))

with bayes:
    st.subheader("Actualizacion de puntos al servicio")

    with st.form("v21_bayes"):
        previa = st.number_input(
            "Probabilidad previa (%)",
            1.0, 99.0, 50.0
        )
        peso = st.number_input(
            "Peso previo", 1, 1000, 20
        )
        wins = st.number_input(
            "Puntos al saque ganados", 0, 1000, 0
        )
        losses = st.number_input(
            "Puntos al saque perdidos", 0, 1000, 0
        )
        run = st.form_submit_button("Actualizar Bayes")

    if run:
        result = motor_bayes_live(
            previa/100, peso, wins, losses
        )
        st.metric(
            "Probabilidad posterior al saque",
            f"{result['posterior']:.2%}"
        )
        st.json(result)



import sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parents[2] / "radar_v21"
MODULE = ROOT / "B44_LIVE12"

if str(MODULE) not in sys.path:
    sys.path.insert(0, str(MODULE))

import dobles_live_v21 as d

st.title("Radar Dobles LIVE V2.1")

st.warning(
    "Modelo experimental. Captura manual. "
    "Validacion predictiva real pendiente."
)

st.caption(
    "Rotacion: A1 - B1 - A2 - B2. "
    "Formato: dos sets y match tie-break decisivo."
)

with st.form("dobles_v21"):

    tour = st.selectbox("Circuito", ["ATP", "WTA"])

    cols = st.columns(2)

    names = []
    probs = []

    for i, label in enumerate(["A1", "B1", "A2", "B2"]):
        with cols[i % 2]:
            names.append(
                st.text_input(
                    f"Jugador {label}", label,
                    key=f"nombre_{i}"
                )
            )
            probs.append(
                st.number_input(
                    f"Puntos ganados al saque {label} (%)",
                    1.0, 99.0, 50.0,
                    key=f"prob_{i}"
                ) / 100
            )

    source = st.text_input(
        "Fuente de las probabilidades",
        "Supuesto manual experimental"
    )

    a, b = st.columns(2)

    with a:
        sa = st.number_input("Sets A", 0, 1, 0)
        ga = st.number_input("Games A", 0, 6, 0)
        pa = st.number_input("Puntos A", 0, 1000, 0)

    with b:
        sb = st.number_input("Sets B", 0, 1, 0)
        gb = st.number_input("Games B", 0, 6, 0)
        pb = st.number_input("Puntos B", 0, 1000, 0)

    st.caption(
        "GAME: 0, 1, 2, 3 equivalen a 0, 15, 30, 40. "
        "4 representa ventaja cuando el formato lo permite."
    )

    phase = st.selectbox(
        "Fase", ["GAME", "TB7", "MTB10"]
    )

    server = st.selectbox(
        "Servidor actual",
        [0, 1, 2, 3],
        format_func=lambda i: ["A1","B1","A2","B2"][i]
    )

    first = st.selectbox(
        "Primer servidor del tie-break",
        [0, 1, 2, 3],
        format_func=lambda i: ["A1","B1","A2","B2"][i]
    )

    no_ad = st.checkbox("Sin ventaja / punto de oro")

    n = st.selectbox(
        "Simulaciones", [1000, 4000, 12000]
    )

    run = st.form_submit_button("Ejecutar motores")

if run:

    state = {
        "sets_a": sa,
        "sets_b": sb,
        "games_a": ga,
        "games_b": gb,
        "puntos_a": pa,
        "puntos_b": pb,
        "servidor": server,
        "fase": phase
    }

    if phase != "GAME":
        state["primer_servidor_tb"] = first

    try:
        d.validate(probs, state, no_ad)

        result = d.comparar(
            probs, state,
            sin_ventaja=no_ad,
            n=n
        )

        st.subheader(
            f"{names[0]} / {names[2]} vs "
            f"{names[1]} / {names[3]}"
        )

        st.caption(f"{tour} | Fuente: {source}")

        st.metric(
            "Diferencia entre motores",
            f"{result['delta_pp']:.2f} pp"
        )

        st.json(result)

    except (ValueError, TypeError, RuntimeError) as e:
        st.error(str(e))

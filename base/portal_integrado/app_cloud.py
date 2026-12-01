import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from safety91 import install
install()

import streamlit as st

st.set_page_config(
    page_title="Radar Deportivo V2.1 Cloud",
    layout="wide"
)

st.sidebar.caption("V2.1 Cloud | Experimental")

pages = {
    "Centro de control": [
        st.Page(
            "pages/inicio_cloud.py",
            title="Inicio",
            default=True
        )
    ],
    "Tenis ATP / WTA": [
        st.Page(
            "pages/singles_cloud.py",
            title="Singles y Bayes LIVE"
        ),
        st.Page(
            "pages/radar_dobles_v21.py",
            title="Dobles LIVE"
        )
    ],
    "Futbol": [
        st.Page(
            "pages/futbol_cloud.py",
            title="Radar Poisson"
        )
    ],
    "Control": [
        st.Page(
            "pages/auditoria_cloud.py",
            title="Auditoria"
        )
    ]
}

st.navigation(pages).run()

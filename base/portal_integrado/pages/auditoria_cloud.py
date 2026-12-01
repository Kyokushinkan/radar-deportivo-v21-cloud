import streamlit as st

st.title("Auditoria y calidad")

st.table([
    {"Control": "Dependencias Linux previas", "Estado": "7/7 PASS"},
    {"Control": "Singles Linux previos", "Estado": "34/34 PASS"},
    {"Control": "Dobles y geografia previos", "Estado": "21/21 PASS"},
    {"Control": "Safety91 Linux previo", "Estado": "12/12 PASS"},
    {"Control": "Nuevo portal Cloud", "Estado": "Pendiente QA"},
    {"Control": "Poisson Cloud", "Estado": "Pendiente QA"},
    {"Control": "Validacion predictiva real", "Estado": "Pendiente"},
    {"Control": "Historicos restringidos", "Estado": "No incluidos"},
    {"Control": "MCP y APIs deportivas", "Estado": "Desactivados"}
])

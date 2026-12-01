import streamlit as st

st.title("Radar Deportivo V2.1 Cloud")
st.caption("Laboratorio privado experimental")

st.warning(
    "Captura manual. Sin datos LIVE automaticos. "
    "Precision predictiva real pendiente de validacion."
)

a, b, c = st.columns(3)
a.metric("Motores Linux", "55/55")
b.metric("Safety91 Linux", "12/12")
c.metric("Dependencias Linux", "7/7")

st.subheader("Modulos disponibles")
st.write("Singles ATP/WTA: Markov, Monte Carlo y Bayes.")
st.write("Dobles ATP/WTA: cuatro servidores individuales.")
st.write("Futbol: sensibilidad Poisson con lambdas manuales.")

st.info(
    "Los historicos, buscador y MatchStat permanecen "
    "en el candidato local hasta acreditar sus permisos."
)

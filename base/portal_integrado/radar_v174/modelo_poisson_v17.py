"""Motor matemático puro para Radar Deportivo V1.7 (laboratorio sin API).

Hipótesis: goles locales y visitantes independientes, con intensidad constante
por minuto y tiempo reglamentario simplificado de 90 minutos.
No es un modelo calibrado ni constituye una recomendación de apuestas.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

DURACION = 90


def _numero_finito_no_negativo(valor: float, nombre: str) -> float:
    try:
        numero = float(valor)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{nombre} debe ser un número.") from exc
    if not math.isfinite(numero) or numero < 0:
        raise ValueError(f"{nombre} debe ser finito y no negativo.")
    return numero


def _entero_no_negativo(valor: int, nombre: str) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
        raise ValueError(f"{nombre} debe ser entero y no negativo.")
    return valor


def probabilidad_poisson_al_menos(lam: float, cantidad: int) -> float:
    """P(N >= cantidad) para N ~ Poisson(lam)."""
    lam = _numero_finito_no_negativo(lam, "lambda")
    cantidad = _entero_no_negativo(cantidad, "cantidad")
    if cantidad == 0:
        return 1.0
    if lam == 0:
        return 0.0
    if cantidad == 1:
        return -math.expm1(-lam)
    acumulado = math.exp(-lam) * math.fsum(
        (lam ** k) / math.factorial(k) for k in range(cantidad)
    )
    return max(0.0, min(1.0, 1.0 - acumulado))


def factor_tiempo(minuto: float) -> float:
    minuto = _numero_finito_no_negativo(minuto, "minuto")
    if minuto > DURACION:
        raise ValueError("El minuto debe estar entre 0 y 90.")
    return max(0.0, (DURACION - minuto) / DURACION)


def probabilidad_over(
    lambda_local: float,
    lambda_visitante: float,
    minuto: float,
    goles_local: int,
    goles_visitante: int,
    linea: float = 1.5,
) -> float:
    """Probabilidad de superar línea de goles con el marcador ya observado."""
    local = _numero_finito_no_negativo(lambda_local, "lambda_local")
    visita = _numero_finito_no_negativo(lambda_visitante, "lambda_visitante")
    gl = _entero_no_negativo(goles_local, "goles_local")
    gv = _entero_no_negativo(goles_visitante, "goles_visitante")
    if linea not in (0.5, 1.5, 2.5, 3.5, 4.5):
        raise ValueError("La línea de goles no está admitida.")
    requeridos = math.floor(linea) + 1 - gl - gv
    if requeridos <= 0:
        return 1.0
    restante = (local + visita) * factor_tiempo(minuto)
    return probabilidad_poisson_al_menos(restante, requeridos)


def probabilidad_ambos_marcan(
    lambda_local: float,
    lambda_visitante: float,
    minuto: float,
    goles_local: int,
    goles_visitante: int,
) -> float:
    """Probabilidad de que ambos anoten >=1, condicionada al marcador."""
    local = _numero_finito_no_negativo(lambda_local, "lambda_local")
    visita = _numero_finito_no_negativo(lambda_visitante, "lambda_visitante")
    gl = _entero_no_negativo(goles_local, "goles_local")
    gv = _entero_no_negativo(goles_visitante, "goles_visitante")
    t = factor_tiempo(minuto)
    prob_local = 1.0 if gl else probabilidad_poisson_al_menos(local * t, 1)
    prob_visita = 1.0 if gv else probabilidad_poisson_al_menos(visita * t, 1)
    return prob_local * prob_visita


def cuota_justa(probabilidad: float) -> float:
    p = float(probabilidad)
    if not math.isfinite(p) or not (0 <= p <= 1):
        raise ValueError("Probabilidad fuera del intervalo [0,1].")
    return math.inf if p == 0 else 1.0 / p


def valor_esperado(probabilidad: float, cuota_decimal: float) -> float:
    """ROI esperado teórico por unidad apostada, sin ajustes de incertidumbre."""
    cuota = float(cuota_decimal)
    if not math.isfinite(cuota) or cuota <= 1:
        raise ValueError("La cuota decimal debe ser mayor que 1.")
    _ = cuota_justa(probabilidad)  # valida p
    return probabilidad * cuota - 1.0


def probabilidad_conjunta_independiente(probabilidades: list[float]) -> float:
    if not probabilidades:
        raise ValueError("Se necesita al menos una probabilidad.")
    for p in probabilidades:
        cuota_justa(p)
    return math.prod(probabilidades)


@dataclass(frozen=True)
class Evaluacion:
    probabilidad: float
    cuota_justa: float
    probabilidad_equilibrio: float
    valor_esperado: float
    diferencia_probabilidades: float
    estado: str


def evaluar_mercado(probabilidad: float, cuota_decimal: float, liquidado: bool = False) -> Evaluacion:
    justa = cuota_justa(probabilidad)
    ev = valor_esperado(probabilidad, cuota_decimal)
    equilibrio = 1 / cuota_decimal
    if liquidado:
        estado = "MERCADO YA RESUELTO: NO EVALUAR EN VIVO"
    elif ev <= 0:
        estado = "SIN VENTAJA SEGÚN ESTE MODELO"
    else:
        estado = "VENTAJA TEÓRICA, NO CONFIRMADA"
    return Evaluacion(probabilidad, justa, equilibrio, ev, probabilidad - equilibrio, estado)

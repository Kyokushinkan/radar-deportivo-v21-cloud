import math
import unittest

from modelo_poisson_v17 import (
    evaluar_mercado,
    factor_tiempo,
    probabilidad_ambos_marcan,
    probabilidad_conjunta_independiente,
    probabilidad_over,
    probabilidad_poisson_al_menos,
    cuota_justa,
    valor_esperado,
)


class TestPoisson(unittest.TestCase):
    def test_poisson_zero(self):
        self.assertEqual(probabilidad_poisson_al_menos(0, 1), 0)

    def test_poisson_cero_requeridos(self):
        self.assertEqual(probabilidad_poisson_al_menos(0, 0), 1)

    def test_poisson_uno(self):
        self.assertAlmostEqual(probabilidad_poisson_al_menos(3.2, 1), 1-math.exp(-3.2))

    def test_poisson_dos(self):
        self.assertAlmostEqual(probabilidad_poisson_al_menos(3.2, 2), 1-math.exp(-3.2)*(1+3.2))

    def test_inicio_3_2_over_1_5(self):
        self.assertAlmostEqual(probabilidad_over(1.7, 1.5, 0, 0, 0, 1.5), 0.8287987433, places=8)

    def test_minuto_15_0_0(self):
        esperado = 1-math.exp(-3.2*75/90)*(1+3.2*75/90)
        self.assertAlmostEqual(probabilidad_over(1.7, 1.5, 15, 0, 0, 1.5), esperado)

    def test_over_cumplido(self):
        self.assertEqual(probabilidad_over(1.7, 1.5, 60, 2, 0, 1.5), 1)

    def test_minuto_90_mercado_pendiente(self):
        self.assertEqual(probabilidad_over(1.7, 1.5, 90, 0, 0, 1.5), 0)

    def test_minuto_90_mercado_cumplido(self):
        self.assertEqual(probabilidad_over(1.7, 1.5, 90, 2, 0, 1.5), 1)

    def test_over_2_5_con_un_gol(self):
        p = probabilidad_over(1.7, 1.5, 45, 1, 0, 2.5)
        self.assertAlmostEqual(p, 1-math.exp(-1.6)*(1+1.6))

    def test_btts_cumplido(self):
        self.assertEqual(probabilidad_ambos_marcan(1.7, 1.5, 75, 1, 1), 1)

    def test_btts_un_equipo_pendiente(self):
        self.assertAlmostEqual(probabilidad_ambos_marcan(1.7, 1.5, 45, 1, 0), 1-math.exp(-0.75))

    def test_btts_inicio(self):
        p = (1-math.exp(-1.7))*(1-math.exp(-1.5))
        self.assertAlmostEqual(probabilidad_ambos_marcan(1.7, 1.5, 0, 0, 0), p)

    def test_factor_tiempo(self):
        self.assertEqual(factor_tiempo(45), 0.5)

    def test_minuto_fuera(self):
        with self.assertRaises(ValueError):
            factor_tiempo(91)

    def test_lambda_negativa(self):
        with self.assertRaises(ValueError):
            probabilidad_over(-1, 1, 0, 0, 0)

    def test_lambda_nan(self):
        with self.assertRaises(ValueError):
            probabilidad_over(float('nan'), 1, 0, 0, 0)

    def test_goles_negativos(self):
        with self.assertRaises(ValueError):
            probabilidad_over(1, 1, 0, -1, 0)

    def test_linea_invalida(self):
        with self.assertRaises(ValueError):
            probabilidad_over(1, 1, 0, 0, 0, 1.75)

    def test_cuota_justa(self):
        self.assertAlmostEqual(cuota_justa(.5), 2)

    def test_cuota_justa_cero(self):
        self.assertEqual(cuota_justa(0), math.inf)

    def test_ev(self):
        self.assertAlmostEqual(valor_esperado(.6, 1.5), -.1)

    def test_cuota_invalida(self):
        with self.assertRaises(ValueError):
            valor_esperado(.6, 1.0)

    def test_parlay(self):
        self.assertAlmostEqual(probabilidad_conjunta_independiente([.836, .838, .866]), .606691888)

    def test_parlay_sin_probabilidades(self):
        with self.assertRaises(ValueError):
            probabilidad_conjunta_independiente([])

    def test_evaluacion_negativa(self):
        self.assertIn("SIN VENTAJA", evaluar_mercado(.606691888, 1.59).estado)

    def test_evaluacion_positiva_no_confirmada(self):
        self.assertIn("NO CONFIRMADA", evaluar_mercado(.75, 1.40).estado)

    def test_evaluacion_liquidada(self):
        self.assertIn("RESUELTO", evaluar_mercado(1, 1.4, liquidado=True).estado)


if __name__ == '__main__':
    unittest.main()

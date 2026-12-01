import unittest, math
from radar_live import *

class LiveTests(unittest.TestCase):
    def p(self,s,pa=.60,pb=.60): return motor_markov_live(pa,pb,s)['probabilidad_a']
    def test_01_symmetry_start(self): self.assertAlmostEqual(self.p(State()),.5)
    def test_02_swap(self):
        s=State(1,0,4,3,30,40,'B'); t=State(0,1,3,4,40,30,'A')
        self.assertAlmostEqual(self.p(s,.63,.55)+self.p(t,.55,.63),1)
    def test_03_point_advantage(self): self.assertGreater(self.p(State(1,1,4,4,40,30)),self.p(State(1,1,4,4,30,40)))
    def test_04_sets_advantage(self): self.assertGreater(self.p(State(1,0)),self.p(State(0,1)))
    def test_05_games_advantage(self): self.assertGreater(self.p(State(1,1,5,3)),self.p(State(1,1,3,5)))
    def test_06_deuce_exact(self):
        r=motor_markov_live(.6,.6,State(1,1,4,4,40,40,'A'))
        self.assertAlmostEqual(r['probabilidad_game_o_tb_a'],.36/.52)
    def test_07_tb_deuce_exact(self): self.assertAlmostEqual(self.p(State(1,1,6,6,6,6,'A')),.5)
    def test_08_tb_late_score(self): self.assertAlmostEqual(self.p(State(1,1,6,6,100,100,'A')),.5)
    def test_09_tb_target10(self): self.assertAlmostEqual(self.p(State(1,1,6,6,9,9,'A',3,10)),.5)
    def test_10_tb_advantage(self): self.assertGreater(self.p(State(1,1,6,6,6,5,'A')),self.p(State(1,1,6,6,5,6,'A')))
    def test_11_tb_rotation(self): self.assertEqual([tb_server('A',i) for i in range(9)],list('ABBAABBAA'))
    def test_12_tb_infer_first(self): self.assertEqual(State(1,1,6,6,4,4,'B').primer_servidor_tb,'B')
    def test_13_tb_bad_rotation(self):
        with self.assertRaises(ValueError): State(1,1,6,6,4,4,'B',3,7,'A')
    def test_14_terminal_match(self):
        with self.assertRaises(ValueError): State(2,0)
    def test_15_terminal_set(self):
        with self.assertRaises(ValueError): State(0,0,6,1)
    def test_16_terminal_game(self):
        with self.assertRaises(ValueError): State(0,0,0,0,4,2)
    def test_17_terminal_tb(self):
        with self.assertRaises(ValueError): State(1,1,6,6,7,5)
    def test_18_invalid_prob(self):
        for p in [0,1,True,float('nan'),float('inf')]:
            with self.assertRaises(ValueError): self.p(State(),p,.6)
    def test_19_invalid_server(self):
        with self.assertRaises(ValueError): State(servidor='C')
    def test_20_adv_score(self): self.assertEqual(State(puntos_a='AD',puntos_b='40').puntos_a,4)
    def test_21_bayes(self): self.assertAlmostEqual(motor_bayes_live(.6,10,8,2)['posterior'],.7)
    def test_22_bayes_empty(self): self.assertAlmostEqual(motor_bayes_live(.6,10,0,0)['posterior'],.6)
    def test_23_bayes_bad_counts(self):
        with self.assertRaises(ValueError): motor_bayes_live(.6,10,-1,2)
    def test_24_mc_reproducible(self):
        s=State(1,1,4,4,30,40,'A'); self.assertEqual(motor_montecarlo_live(.6,.55,s,1000,1),motor_montecarlo_live(.6,.55,s,1000,1))
    def test_25_mc_live_agreement(self):
        r=comparador_motores_live(.6,.55,State(1,1,4,4,40,40,'A'),20000,42); self.assertLess(r['delta_pp'],2)
    def test_26_mc_tb_agreement(self):
        r=motor_tiebreak_live(.55,.6,State(1,1,6,6,4,4,'B'),20000,42); self.assertLess(abs(r['markov_a']-r['montecarlo_a']),.02)
    def test_27_mc_prematch(self):
        r=comparador_motores_live(.63,.55,State(),10000,42); self.assertLess(r['delta_pp'],2)
        self.assertAlmostEqual(sum(r['montecarlo']['distribucion_resultados'].values()),1)
    def test_28_mc_set_transition(self):
        r=comparador_motores_live(.61,.57,State(0,0,6,6,5,5,'A'),10000,42); self.assertLess(r['delta_pp'],2)
        self.assertLess(abs(r['markov']['probabilidad_set_a']-r['montecarlo']['probabilidad_set_a']),.02)
    def test_29_bo5(self): self.assertAlmostEqual(self.p(State(mejor_de=5)),.5)
    def test_30_mc_validation_label(self): self.assertEqual(motor_montecarlo_live(.6,.6,State(1,1,6,6),10)['validacion'],'NO_VALIDADO_REAL')
    def test_31_tb_only(self):
        with self.assertRaises(ValueError): motor_tiebreak_live(.6,.6,State())
    def test_32_mc_10_point(self):
        r=motor_tiebreak_live(.6,.55,State(1,1,6,6,8,8,'A',3,10),20000,42); self.assertLess(abs(r['markov_a']-r['montecarlo_a']),.02)
    def test_33_no_future_points(self):
        self.assertGreater(self.p(State(1,1,5,4,40,0,'A')), .95)
    def test_34_unsupported_format(self):
        with self.assertRaises(ValueError): State(mejor_de=1)

if __name__=='__main__': unittest.main(verbosity=2)

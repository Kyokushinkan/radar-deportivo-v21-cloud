import unittest
import tempfile
import sqlite3
from pathlib import Path
from contextlib import closing
import dobles_live_v21 as d
import geografia_v21 as g

P=[.63,.60,.55,.58]
S=dict(sets_a=1,sets_b=1,games_a=0,games_b=0,puntos_a=4,puntos_b=4,servidor=0,fase='MTB10',primer_servidor_tb=0)
G=dict(sets_a=0,sets_b=0,games_a=4,games_b=4,puntos_a=3,puntos_b=3,servidor=0,fase='GAME')

class Dobles(unittest.TestCase):
    def test_rotation(self):
        self.assertEqual([d.tb_server(0,i) for i in range(9)],[0,1,1,2,2,3,3,0,0])
    def test_equal(self):
        self.assertAlmostEqual(d.markov([.5]*4,S)['probabilidad_a'],.5)
    def test_late(self):
        self.assertAlmostEqual(d.markov([.5]*4,{**S,'puntos_a':30,'puntos_b':30,'servidor':2})['probabilidad_a'],.5)
    def test_point_advantage(self):
        a=d.markov(P,S)['probabilidad_a']
        b=d.markov(P,{**S,'puntos_a':5,'servidor':1})['probabilidad_a']
        self.assertGreater(b,a)
    def test_game_noad(self):
        self.assertAlmostEqual(d._game_prob(.65,3,3,True),.65)
    def test_game_adv(self):
        self.assertAlmostEqual(d._game_prob(.65,3,3,False),.65**2/(.65**2+.35**2))
    def test_game_equal(self):
        self.assertAlmostEqual(d.markov([.5]*4,G)['probabilidad_a'],.5)
    def test_game_mc(self):
        self.assertLess(d.comparar(P,G,n=12000)['delta_pp'],2.5)
    def test_mtb_mc(self):
        self.assertLess(d.comparar(P,S,n=12000)['delta_pp'],2.5)
    def test_tb7_mc(self):
        state={**S,'sets_a':0,'sets_b':1,'games_a':6,'games_b':6,'fase':'TB7'}
        self.assertLess(d.comparar(P,state,n=12000)['delta_pp'],2.5)
    def test_adv_mc(self):
        self.assertLess(d.comparar(P,G,False,n=12000)['delta_pp'],2.5)
    def test_seed(self):
        self.assertEqual(d.montecarlo(P,S,n=100),d.montecarlo(P,S,n=100))
    def test_wrong_rotation(self):
        with self.assertRaises(ValueError): d.markov(P,{**S,'servidor':3})
    def test_missing(self):
        with self.assertRaises(ValueError): d.markov(P,{})
    def test_wrong_prob(self):
        with self.assertRaises(ValueError): d.markov([.6,.5,.4,float('nan')],S)
    def test_completed(self):
        with self.assertRaises(ValueError): d.markov(P,{**S,'puntos_a':10,'puntos_b':8,'servidor':1})
    def test_invalid_format(self):
        with self.assertRaises(ValueError): d.markov(P,{**G,'fase':'SET3'})
    def test_no_ad_invalid_adv(self):
        with self.assertRaises(ValueError): d.markov(P,{**G,'puntos_a':4})
    def test_single_server_effect(self):
        self.assertGreater(d.markov([.75,.6,.55,.58],S)['probabilidad_a'],d.markov(P,S)['probabilidad_a'])
    def test_label(self):
        self.assertEqual(d.markov(P,S)['validacion'],'NO_VALIDADO_REAL')

class Geo(unittest.TestCase):
    def test_catalogo_y_perfil(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
            db=Path(tmp)/'synthetic.sqlite3'
            with closing(sqlite3.connect(db)) as con:
                con.execute('''CREATE TABLE historico_descriptivo(tour,proveedor,torneo_id,fecha_torneo,torneo_nombre,superficie,indoor,ordinario,ganador_id,perdedor_id)''')
                con.executemany('INSERT INTO historico_descriptivo VALUES(?,?,?,?,?,?,?,?,?,?)',[
                    ('ATP','TML','x','2025-01-01','X','HARD','1',None,'10','11'),
                    ('WTA','SACKMANN','x','2025-01-01','X','CLAY','DESCONOCIDO',1,'10','12'),
                    ('WTA','SACKMANN','x','2025-01-01','X','CLAY','DESCONOCIDO',0,'10','13')])
                con.commit()
            before=db.read_bytes()
            cat=g.catalogo(db)
            self.assertEqual(len(cat),2)
            self.assertEqual(sum(r['registros'] for r in cat),2)
            self.assertTrue(all(r['pais'] is None for r in cat))
            self.assertEqual(g.perfil(db,'WTA','10','x')['ediciones'][0]['registros'],1)
            self.assertEqual(db.read_bytes(),before)
if __name__=='__main__': unittest.main()

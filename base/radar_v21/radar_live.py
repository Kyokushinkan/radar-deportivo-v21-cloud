"""Candidate singles tennis LIVE engine. No external data or production writes."""
from dataclasses import dataclass, asdict
from functools import lru_cache
from math import isfinite, sqrt
from random import Random
import json, argparse

LABEL = {'tipo_datos':'SINTETICO_O_MANUAL', 'validacion':'NO_VALIDADO_REAL'}

def other(s): return 'B' if s == 'A' else 'A'

def prob(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not isfinite(x) or not 0 < x < 1:
        raise ValueError('Probabilidad debe ser finita y estar estrictamente entre 0 y 1')
    return float(x)

def integer(x, name, minimum=0):
    if type(x) is not int or x < minimum: raise ValueError(f'{name}: entero >= {minimum} requerido')
    return x

def tb_server(first, total):
    return first if total == 0 or ((total-1)//2)%2 == 1 else other(first)

def won(a,b,target): return a >= target and a-b >= 2

def game_points(a,b):
    if isinstance(a,str) or isinstance(b,str):
        conv={'0':0,'15':1,'30':2,'40':3,'AD':4,'A':4}
        if str(a).upper() not in conv or str(b).upper() not in conv: raise ValueError('Marcador de puntos inválido')
        a,b=conv[str(a).upper()],conv[str(b).upper()]
    elif max(a,b) >= 15:
        conv={0:0,15:1,30:2,40:3}
        if a not in conv or b not in conv: raise ValueError('Marcador de puntos inválido')
        a,b=conv[a],conv[b]
    integer(a,'puntos_a'); integer(b,'puntos_b')
    if max(a,b)>4 or won(a,b,4) or won(b,a,4): raise ValueError('Game ya terminado o marcador inválido')
    return a,b

@dataclass(frozen=True)
class State:
    sets_a:int=0; sets_b:int=0
    games_a:int=0; games_b:int=0
    puntos_a:int=0; puntos_b:int=0
    servidor:str='A'; mejor_de:int=3
    tiebreak_decisivo:int=7
    primer_servidor_tb:str|None=None

    def __post_init__(self):
        for name in ('sets_a','sets_b','games_a','games_b','mejor_de','tiebreak_decisivo'):
            integer(getattr(self,name),name)
        if self.mejor_de not in (3,5) or self.tiebreak_decisivo not in (7,10): raise ValueError('Formato no soportado')
        if self.servidor not in ('A','B'): raise ValueError('Servidor debe ser A o B')
        if max(self.sets_a,self.sets_b)>=self.mejor_de//2+1: raise ValueError('Partido ya terminado')
        a,b=self.games_a,self.games_b
        if max(a,b)>6 or won(a,b,6) or won(b,a,6): raise ValueError('Set ya terminado o marcador inválido')
        if a==b==6:
            integer(self.puntos_a,'puntos_a'); integer(self.puntos_b,'puntos_b')
            if self.puntos_a+self.puntos_b>10000: raise ValueError('Marcador TB fuera de rango')
            if won(self.puntos_a,self.puntos_b,self.target) or won(self.puntos_b,self.puntos_a,self.target): raise ValueError('Tie-break ya terminado')
            first=self.primer_servidor_tb
            if first is None:
                first='A' if tb_server('A',self.puntos_a+self.puntos_b)==self.servidor else 'B'
                object.__setattr__(self,'primer_servidor_tb',first)
            if first not in ('A','B') or tb_server(first,self.puntos_a+self.puntos_b)!=self.servidor: raise ValueError('Rotación TB incoherente')
        else:
            if self.primer_servidor_tb is not None: raise ValueError('primer_servidor_tb solo con 6-6')
            a,b=game_points(self.puntos_a,self.puntos_b)
            object.__setattr__(self,'puntos_a',a); object.__setattr__(self,'puntos_b',b)
    @property
    def target(self): return self.tiebreak_decisivo if self.sets_a==self.sets_b==self.mejor_de//2 else 7


def _state(state): return state if isinstance(state,State) else State(**state)

def markov_engine(pa,pb,state):
    pa,pb=prob(pa),prob(pb); s=_state(state); need=s.mejor_de//2+1
    def q(server): return pa if server=='A' else 1-pb
    @lru_cache(None)
    def game(a,b,server):
        p=q(server)
        if won(a,b,4): return 1.
        if won(b,a,4): return 0.
        if a>=3 and b>=3 and a==b: return p*p/(p*p+(1-p)**2)
        return p*game(a+1,b,server)+(1-p)*game(a,b+1,server)
    @lru_cache(None)
    def tb(a,b,first,target):
        if won(a,b,target): return 1.
        if won(b,a,target): return 0.
        p=q(tb_server(first,a+b))
        if a==b and a>=target-1:
            r=q(tb_server(first,a+b+1))
            return p*r/(p*r+(1-p)*(1-r))
        return p*tb(a+1,b,first,target)+(1-p)*tb(a,b+1,first,target)
    @lru_cache(None)
    def match(sa,sb,ga,gb,server):
        if sa==need: return 1.
        if sb==need: return 0.
        if won(ga,gb,6): return match(sa+1,sb,0,0,server)
        if won(gb,ga,6): return match(sa,sb+1,0,0,server)
        if ga==gb==6:
            t=s.tiebreak_decisivo if sa==sb==need-1 else 7
            p=tb(0,0,server,t); ns=other(server)
            return p*match(sa+1,sb,0,0,ns)+(1-p)*match(sa,sb+1,0,0,ns)
        p=game(0,0,server); ns=other(server)
        return p*match(sa,sb,ga+1,gb,ns)+(1-p)*match(sa,sb,ga,gb+1,ns)
    @lru_cache(None)
    def setprob(ga,gb,server):
        if won(ga,gb,6): return 1.
        if won(gb,ga,6): return 0.
        if ga==gb==6: return tb(0,0,server,s.target)
        p=game(0,0,server); ns=other(server)
        return p*setprob(ga+1,gb,ns)+(1-p)*setprob(ga,gb+1,ns)
    if s.games_a==s.games_b==6:
        p=tb(s.puntos_a,s.puntos_b,s.primer_servidor_tb,s.target); ns=other(s.primer_servidor_tb)
        match_p=p*match(s.sets_a+1,s.sets_b,0,0,ns)+(1-p)*match(s.sets_a,s.sets_b+1,0,0,ns)
        return match_p,p,p
    p=game(s.puntos_a,s.puntos_b,s.servidor); ns=other(s.servidor)
    m=p*match(s.sets_a,s.sets_b,s.games_a+1,s.games_b,ns)+(1-p)*match(s.sets_a,s.sets_b,s.games_a,s.games_b+1,ns)
    sp=p*setprob(s.games_a+1,s.games_b,ns)+(1-p)*setprob(s.games_a,s.games_b+1,ns)
    return m,sp,p


def motor_markov_live(pa,pb,state):
    s=_state(state); m,sp,g=markov_engine(pa,pb,s)
    return {**LABEL,'motor':'MARKOV_LIVE','estado':asdict(s),'pa':pa,'pb':pb,'probabilidad_a':m,'probabilidad_b':1-m,'probabilidad_set_a':sp,'probabilidad_game_o_tb_a':g}


def motor_montecarlo_live(pa,pb,state,n=10000,seed=20261130):
    pa,pb=prob(pa),prob(pb); s=_state(state); integer(n,'n',1); integer(seed,'seed')
    if n>100000: raise ValueError('Máximo 100000 simulaciones')
    rng=Random(seed); need=s.mejor_de//2+1
    def point(server): return rng.random() < (pa if server=='A' else 1-pb)
    def contest(a,b,server,target,tie=False):
        first=server
        for _ in range(100000):
            if won(a,b,target): return True
            if won(b,a,target): return False
            if point(tb_server(first,a+b) if tie else server): a+=1
            else: b+=1
        raise RuntimeError('Límite de puntos superado; sin resultado imputado')
    victories=sets_won=0; results={}
    for _ in range(n):
        sa,sb,ga,gb,server=s.sets_a,s.sets_b,s.games_a,s.games_b,s.servidor
        a,b=s.puntos_a,s.puntos_b; first=s.primer_servidor_tb; current=True
        while sa<need and sb<need:
            if ga==gb==6:
                first=first or server
                target=s.tiebreak_decisivo if sa==sb==need-1 else 7
                w=contest(a,b,first,target,True); server=other(first); done=True
            else:
                w=contest(a,b,server,4); server=other(server)
                ga+=int(w); gb+=int(not w); done=won(ga,gb,6) or won(gb,ga,6)
                if done: w=ga>gb
            a=b=0; first=None
            if done:
                if current: sets_won+=int(w); current=False
                sa+=int(w); sb+=int(not w); ga=gb=0
        victories+=int(sa==need); key=f'{sa}-{sb}'; results[key]=results.get(key,0)+1
    p=victories/n; z=1.95996398454; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return {**LABEL,'motor':'MONTECARLO_LIVE','estado':asdict(s),'pa':pa,'pb':pb,'n':n,'seed':seed,'victorias_a':victories,'probabilidad_a':p,'probabilidad_b':1-p,'probabilidad_set_a':sets_won/n,'ic95_error_simulacion':[max(0,c-h),min(1,c+h)],'distribucion_resultados':{k:v/n for k,v in sorted(results.items())}}


def motor_bayes_live(previa,peso,ganados,perdidos):
    previa=prob(previa); integer(ganados,'ganados'); integer(perdidos,'perdidos')
    if isinstance(peso,bool) or not isinstance(peso,(float,int)) or not isfinite(peso) or peso<=0: raise ValueError('Peso previo positivo requerido')
    a=previa*peso+ganados; b=(1-previa)*peso+perdidos
    return {**LABEL,'motor':'BAYES_LIVE','previa':previa,'peso':peso,'puntos_servicio_ganados':ganados,'puntos_servicio_perdidos':perdidos,'posterior':a/(a+b),'alpha':a,'beta':b,'desviacion':sqrt(a*b/((a+b)**2*(a+b+1))),'advertencia':'Actualiza puntos al saque, no victoria del partido. No duplicar observaciones.'}


def motor_tiebreak_live(pa,pb,state,n=10000,seed=20261130):
    s=_state(state)
    if s.games_a!=6 or s.games_b!=6: raise ValueError('Se requiere marcador 6-6')
    # Simulación del set en curso; el set se resuelve solo por el desempate.
    m=motor_markov_live(pa,pb,s); mc=motor_montecarlo_live(pa,pb,s,n,seed)
    return {**LABEL,'motor':'TIEBREAK_LIVE','estado':asdict(s),'markov_a':m['probabilidad_set_a'],'montecarlo_a':mc['probabilidad_set_a'],'n':n,'seed':seed}


def comparador_motores_live(pa,pb,state,n=10000,seed=20261130):
    m=motor_markov_live(pa,pb,state); mc=motor_montecarlo_live(pa,pb,state,n,seed)
    return {**LABEL,'markov':m,'montecarlo':mc,'delta_pp':100*abs(m['probabilidad_a']-mc['probabilidad_a']),'advertencia':'Coincidencia numérica no implica calibración predictiva.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archivo_json');args=p.parse_args()
    with open(args.archivo_json,encoding='utf-8') as f: data=json.load(f)
    print(json.dumps(comparador_motores_live(**data),ensure_ascii=False,indent=2))

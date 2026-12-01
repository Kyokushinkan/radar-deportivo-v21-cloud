"""Experimental fixed-order doubles, two sets with a 10-point match tiebreak.
Order is A1,B1,A2,B2 (or any alternating A/B order), held across sets.
Effective point probabilities include receiver effects only if supplied in inputs.
"""
from functools import lru_cache
import math
import random


def _int(v, name, lo=0, hi=None):
    if type(v) is not int or v < lo or (hi is not None and v > hi):
        raise ValueError(name)
    return v


def _prob(x):
    if type(x) not in (float, int) or not math.isfinite(x) or not 0 < x < 1:
        raise ValueError('PROBABILIDAD_INVALIDA')
    return float(x)


def tb_server(first, n):
    return (first + (n+1)//2) % 4


def _a_point(ps, s):
    return ps[s] if s % 2 == 0 else 1-ps[s]


def _tb_prob(ps, first, a, b, target):
    @lru_cache(None)
    def rec(x,y):
        if max(x,y)>=target and abs(x-y)>=2:
            return float(x>y)
        if x==y and x>=target-1:
            # Four two-point blocks return the service phase to its origin.
            numerator, survive = 0.0, 1.0
            for j in range(4):
                n=2*x+2*j
                p=_a_point(ps,tb_server(first,n))
                q=_a_point(ps,tb_server(first,n+1))
                numerator += survive*p*q
                survive *= p*(1-q)+(1-p)*q
            return numerator/(1-survive)
        p=_a_point(ps,tb_server(first,x+y))
        return p*rec(x+1,y)+(1-p)*rec(x,y+1)
    return rec(a,b)


def _game_prob(p,a,b,no_ad):
    @lru_cache(None)
    def rec(x,y):
        if max(x,y)>=4 and (no_ad or abs(x-y)>=2):
            return float(x>y)
        if not no_ad and x==y and x>=3:
            return p*p/(p*p+(1-p)*(1-p))
        return p*rec(x+1,y)+(1-p)*rec(x,y+1)
    return rec(a,b)


def validate(probabilidades, estado, sin_ventaja):
    if not isinstance(probabilidades,(list,tuple)) or len(probabilidades)!=4:
        raise ValueError('CUATRO_PROBABILIDADES_REQUERIDAS')
    ps=tuple(map(_prob,probabilidades))
    if type(sin_ventaja) is not bool or not isinstance(estado,dict):
        raise ValueError('FORMATO_INVALIDO')
    req={'sets_a','sets_b','games_a','games_b','puntos_a','puntos_b','servidor','fase'}
    if not req <= estado.keys() or estado.keys()-req-{'primer_servidor_tb'}:
        raise ValueError('ESTADO_INCOMPLETO_O_CLAVES_DESCONOCIDAS')
    sa,sb=[_int(estado[k],k,0,1) for k in ('sets_a','sets_b')]
    ga,gb=[_int(estado[k],k,0,6) for k in ('games_a','games_b')]
    a,b=[_int(estado[k],k,0,1000) for k in ('puntos_a','puntos_b')]
    s=_int(estado['servidor'],'servidor',0,3)
    fase=estado['fase']; first=estado.get('primer_servidor_tb')
    if fase=='GAME':
        if sa==sb==1 or ga==gb==6 or (max(ga,gb)==6 and min(ga,gb)<=4) or first is not None:
            raise ValueError('FASE_GAME_INVALIDA')
        if no_ad_terminal(a,b,sin_ventaja):
            raise ValueError('GAME_TERMINADO')
        if max(a,b)>4 or (max(a,b)==4 and min(a,b)!=3) or (sin_ventaja and max(a,b)>3):
            raise ValueError('PUNTOS_GAME_INVALIDOS')
    elif fase in ('TB7','MTB10'):
        if fase=='TB7' and (ga!=6 or gb!=6 or sa==sb==1):
            raise ValueError('FASE_TB7_INVALIDA')
        if fase=='MTB10' and (sa,sb,ga,gb)!=(1,1,0,0):
            raise ValueError('FASE_MTB10_INVALIDA')
        first=_int(first,'primer_servidor_tb',0,3)
        if tb_server(first,a+b)!=s:
            raise ValueError('ROTACION_TB_INCONSISTENTE')
        target=7 if fase=='TB7' else 10
        if max(a,b)>=target and abs(a-b)>=2:
            raise ValueError('TIEBREAK_TERMINADO')
    else:
        raise ValueError('FASE_NO_SOPORTADA')
    return ps,(sa,sb,ga,gb,a,b,s,fase,first)


def no_ad_terminal(a,b,no_ad):
    return max(a,b)>=4 and (no_ad or abs(a-b)>=2)


def markov(probabilidades, estado, sin_ventaja=True):
    ps,initial=validate(probabilidades,estado,sin_ventaja)
    @lru_cache(None)
    def nuevo_set(sa,sb,s):
        if sa==2 or sb==2: return float(sa==2)
        if sa==sb==1: return _tb_prob(ps,s,0,0,10)
        return game(sa,sb,0,0,s)
    def fin_set(sa,sb,s,gana):
        return nuevo_set(sa+int(gana),sb+int(not gana),s)
    def fin_game(sa,sb,ga,gb,s,gana):
        ga+=int(gana); gb+=int(not gana); s=(s+1)%4
        if max(ga,gb)>=6 and abs(ga-gb)>=2:
            return fin_set(sa,sb,s,ga>gb)
        if ga==gb==6:
            p=_tb_prob(ps,s,0,0,7)
            return p*fin_set(sa,sb,(s+1)%4,True)+(1-p)*fin_set(sa,sb,(s+1)%4,False)
        return game(sa,sb,ga,gb,s)
    @lru_cache(None)
    def game(sa,sb,ga,gb,s):
        p=_game_prob(_a_point(ps,s),0,0,sin_ventaja)
        return p*fin_game(sa,sb,ga,gb,s,True)+(1-p)*fin_game(sa,sb,ga,gb,s,False)
    sa,sb,ga,gb,a,b,s,fase,first=initial
    if fase=='GAME':
        p=_game_prob(_a_point(ps,s),a,b,sin_ventaja)
        result=p*fin_game(sa,sb,ga,gb,s,True)+(1-p)*fin_game(sa,sb,ga,gb,s,False)
    elif fase=='MTB10':
        result=_tb_prob(ps,first,a,b,10)
    else:
        p=_tb_prob(ps,first,a,b,7)
        result=p*fin_set(sa,sb,(first+1)%4,True)+(1-p)*fin_set(sa,sb,(first+1)%4,False)
    return {'motor':'MARKOV_DOBLES_LIVE','probabilidad_a':result,'probabilidad_b':1-result,
            'estado':dict(estado),'validacion':'NO_VALIDADO_REAL','rotacion':'FIJA_ENTRE_SETS'}


def montecarlo(probabilidades, estado, sin_ventaja=True, n=10000, seed=20261130):
    ps,initial=validate(probabilidades,estado,sin_ventaja)
    _int(n,'n',1,100000); _int(seed,'seed',0)
    rng=random.Random(seed)
    wins=0
    for _ in range(n):
        sa,sb,ga,gb,a,b,s,fase,first=initial
        steps=0
        while sa<2 and sb<2:
            steps+=1
            if steps>200000: raise RuntimeError('LIMITE_SIMULACION')
            if fase!='GAME': s=tb_server(first,a+b)
            gana=rng.random()<_a_point(ps,s)
            a+=int(gana); b+=int(not gana)
            if fase=='GAME':
                if not no_ad_terminal(a,b,sin_ventaja): continue
                ga+=int(a>b); gb+=int(b>a); s=(s+1)%4; a=b=0
                if max(ga,gb)>=6 and abs(ga-gb)>=2:
                    sa+=int(ga>gb); sb+=int(gb>ga); ga=gb=0
                elif ga==gb==6: fase='TB7'; first=s
            else:
                target=7 if fase=='TB7' else 10
                if max(a,b)<target or abs(a-b)<2: continue
                sa+=int(a>b); sb+=int(b>a)
                s=(first+1)%4; ga=gb=a=b=0; fase='GAME'; first=None
            if sa==sb==1 and fase=='GAME': fase='MTB10'; first=s
        wins+=int(sa==2)
    p=wins/n
    return {'motor':'MONTECARLO_DOBLES_LIVE','probabilidad_a':p,'probabilidad_b':1-p,'n':n,'seed':seed,
            'estado':dict(estado),'validacion':'NO_VALIDADO_REAL','rotacion':'FIJA_ENTRE_SETS'}


def comparar(probabilidades,estado,sin_ventaja=True,n=10000,seed=20261130):
    m=markov(probabilidades,estado,sin_ventaja)
    mc=montecarlo(probabilidades,estado,sin_ventaja,n,seed)
    return {'markov':m,'montecarlo':mc,'delta_pp':100*abs(m['probabilidad_a']-mc['probabilidad_a']),
            'validacion':'NO_VALIDADO_REAL'}

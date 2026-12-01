"""Read-only inventory of tournament editions; no country inference from player IOC."""
import argparse
import json
import sqlite3
from pathlib import Path
from contextlib import closing


def abrir(db):
    db=Path(db).resolve(strict=True)
    for suffix in ('-wal','-shm'):
        if Path(str(db)+suffix).exists(): raise RuntimeError('SQLITE_AUXILIAR')
    con=sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True)
    con.row_factory=sqlite3.Row
    con.execute('PRAGMA query_only=ON')
    return con


def catalogo(db):
    with closing(abrir(db)) as con:
        sql='''SELECT tour,proveedor,torneo_id,fecha_torneo,
           GROUP_CONCAT(DISTINCT torneo_nombre) AS nombres,
           GROUP_CONCAT(DISTINCT superficie) AS superficies,
           GROUP_CONCAT(DISTINCT indoor) AS indoor_original,
           COUNT(*) AS registros
           FROM historico_descriptivo
           WHERE tour='ATP' OR (tour='WTA' AND ordinario=1)
           GROUP BY tour,proveedor,torneo_id,fecha_torneo
           ORDER BY tour,proveedor,fecha_torneo,torneo_id'''
        return [dict(r,pais=None,ciudad=None,fuente_geografica=None,
                     estado_geografico='SIN_VERIFICAR') for r in con.execute(sql)]


def perfil(db,tour,jugador_id,torneo_id):
    if tour not in ('ATP','WTA') or not str(jugador_id).strip() or not str(torneo_id).strip():
        raise ValueError('IDENTIDAD_O_TORNEO_INVALIDO')
    proveedor={'ATP':'TML','WTA':'SACKMANN'}[tour]
    with closing(abrir(db)) as con:
        sql='''SELECT fecha_torneo,superficie,indoor,
               COUNT(*) AS registros,
               SUM(CASE WHEN ganador_id=? THEN 1 ELSE 0 END) AS registros_ganador
               FROM historico_descriptivo WHERE tour=? AND proveedor=? AND torneo_id=?
               AND (ganador_id=? OR perdedor_id=?)
               AND (tour='ATP' OR ordinario=1)
               GROUP BY fecha_torneo,superficie,indoor ORDER BY fecha_torneo'''
        rows=[dict(r) for r in con.execute(sql,(str(jugador_id),tour,proveedor,str(torneo_id),str(jugador_id),str(jugador_id)))]
    return {'tour':tour,'proveedor':proveedor,'jugador_id':str(jugador_id),'torneo_id':str(torneo_id),
            'ediciones':rows,'pais':None,'validacion':'DESCRIPTIVO_NO_PREDICTIVO',
            'advertencia':'Registros, no victorias competitivas validadas; torneo_id no identifica necesariamente una sede recurrente.'}


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('db'); p.add_argument('salida'); a=p.parse_args()
    rows=catalogo(a.db)
    with Path(a.salida).open('x',encoding='utf-8') as f:
        json.dump(rows,f,ensure_ascii=False,indent=2)
    print('EDICIONES_CATALOGADAS='+str(len(rows)))
    print('REGISTROS_DESCRIPTIVOS='+str(sum(r['registros'] for r in rows)))
    print('PAISES_VERIFICADOS=0')
    print('CATALOGO_GEOGRAFICO_CANDIDATO=PASS')

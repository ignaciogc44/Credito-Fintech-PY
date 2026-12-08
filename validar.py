"""Controles de fuente, filtros y exportaciones; ejecutar después de preparar_datos.py."""
import json
import re
from pathlib import Path
import app

for vista in ['panorama','inclusion','proveedores','fondeo','participacion','geografia']:
    for inicio,fin in [('2024-07','2026-07'),('2019-01','2024-12'),('2019-01','2019-02'),
                       ('2026-07','2026-07'),('2026-07','2024-07')]:
        resultado=app.actualizar(vista,inicio,fin,'anual',['Fintech','Cooperativas y mutuales'])
        exportacion=app.exportar(vista,inicio,fin,['Fintech','Cooperativas y mutuales'])
        if inicio>fin and vista not in ['proveedores','geografia']:assert exportacion.empty
        if vista=='proveedores':assert len(exportacion)==2 and set(exportacion.fecha)=={fin}
        if vista=='fondeo' and not exportacion.empty:assert not any(exportacion.periodo=='III-26')
    print(vista, 'OK: reciente, tesis, sin TNA, un mes e intervalo invertido')
assert app.exportar('proveedores','2024-07','2026-07',[]).empty
assert app.exportar('inclusion','2026-01','2026-07',[]).query("universo == 'Total PNFC BCRA'").shape[0]==7
assert app.reset(1)[:3]==('2019-01','2026-07','anual')
assert app.cambio(app.FINTECH.iloc[-1],app.FINTECH.iloc[0],'deudores').startswith('Sin comparación')
assert len(app.FINTECH)==91 and not app.FINTECH.fecha.duplicated().any()
assert app.FINTECH.fecha.tolist()==[str(p) for p in app.pd.period_range('2019-01','2026-07',freq='M')]
assert app.FINTECH.iloc[-1].deudores==7879324
assert abs(app.FINTECH.iloc[-1].irregularidad_pct-29.6)<1e-9
assert app.app.server.test_client().get('/_dash-layout').status_code==200
assert app.app.server.test_client().get('/_dash-dependencies').status_code==200

# El HTML es referencia y un control adicional, nunca fuente de construcción.
referencia=Path(__file__).resolve().parent / 'referencias' / 'tablero_original.html'
if referencia.exists():
    h=json.loads(re.search(r'const datos=(\[.*?\]);',referencia.read_text(encoding='utf-8'),re.S).group(1))
    for metric,key,tol in [('deudores','n',0),('irregularidad_pct','r',1e-9),
                           ('saldo_real_billones','b',.000001),('tna_pct','p',.000001)]:
        diferencias=[]
        for r in h:
            actual=app.FINTECH[app.FINTECH.fecha==r['m']].iloc[0][metric]
            if r[key] is not None and abs(actual-r[key])>tol:diferencias.append(r['m'])
        assert not diferencias,(metric,diferencias)
        print(metric, 'coincide con el HTML en toda la historia disponible')
print('Datos, controles, exportaciones y rutas Dash: OK')

geo=app.exportar('geografia','2026-07','2019-01',[])
assert len(geo)==24 and geo.provincia.nunique()==24 and set(geo.fecha)=={'2023-06'}
assert app.actualizar('geografia','2026-07','2019-01','anual',[])[6]=={'display':'none'}
q=app.participacion_datos(app.FINTECH)
assert q.participacion_saldo_pnfc_pct.between(0,100).all()
assert abs(sum(x['porcentaje'] for x in app.PERFILES['genero'])-100)<1e-9
assert abs(sum(x['clientes_millones'] for x in app.PERFILES['exclusividad'])-8.1)<1e-9
for vista in ['inclusion','participacion','geografia']:
    hijos=app.actualizar(vista,'2019-01','2026-07','anual',[])[0]
    json.dumps(hijos,cls=__import__('plotly.utils',fromlist=['PlotlyJSONEncoder']).PlotlyJSONEncoder)
print('Participación, perfiles ITBA y 24 jurisdicciones: OK')

# Control independiente contra las etiquetas del PDF y cobertura de los filtros.
serie=app.exclusividad_mensual('2019-01','2026-07')
assert len(serie)==24 and serie.fecha.nunique()==24
assert tuple(serie.iloc[0][['fecha','exclusivos_millones','compartidos_millones']])==('2024-03',1.3,2.4)
assert tuple(serie.iloc[-1][['fecha','exclusivos_millones','compartidos_millones']])==('2026-02',2.3,5.8)
assert serie.set_index('fecha').loc['2025-07','exclusivos_millones']==2.1
assert app.exclusividad_mensual('2019-01','2024-02').empty
assert app.exclusividad_mensual('2026-03','2026-07').empty
for inicio,fin,cantidad in [('2025-01','2025-12',12),('2026-02','2026-02',1),('2019-01','2019-12',0),('2026-03','2026-07',0)]:
    exportacion=app.exportar('inclusion',inicio,fin,[])
    assert len(exportacion[exportacion.universo=='Fintech Cámara/ITBA · serie mensual'])==cantidad
print('Serie mensual ITBA: fuente, extremos y filtros sin extrapolación OK')

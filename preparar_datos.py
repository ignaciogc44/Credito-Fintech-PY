"""Reconstruye las series desde los XLSX públicos, sin depender del HTML recibido."""
from pathlib import Path
from datetime import datetime
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent
if (ROOT / '.deps').exists():
    sys.path.insert(0, str(ROOT / '.deps'))
import openpyxl

BASE = 'https://www.bcra.gob.ar/archivos/Pdfs/PublicacionesEstadisticas/informes/'
SERIES = 'series-informe-proveedores-no-financieros-credito-noviembre-2026.xlsx'
ANEXO = 'proveedores-no-financieros-credito-anexo-estadistico-2026-11.xlsx'
MESES = 'ene feb mar abr may jun jul ago sept oct nov dic'.split()


def fecha(v):
    if isinstance(v, datetime):
        return v.strftime('%Y-%m')
    if isinstance(v, str) and '-' in v:
        partes = v.split('-')
        if len(partes)==2 and partes[0] in MESES and partes[1].isdigit():
            m, y = partes
            return f'20{y}-{MESES.index(m)+1:02d}'
    return None


def tabla(w, hoja, filas=50):
    return list(w[hoja].iter_rows(max_row=filas, max_col=110, values_only=True))


def serie(t, cabecera, fila, inicio):
    return {fecha(d): t[fila-1][c] for c, d in enumerate(t[cabecera-1])
            if c >= inicio and fecha(d) and isinstance(t[fila-1][c], (int, float))}


def construir():
    a = openpyxl.load_workbook(ROOT / 'data/raw' / ANEXO, data_only=True, read_only=True)
    s = openpyxl.load_workbook(ROOT / 'data/raw' / SERIES, data_only=True, read_only=True)
    grupo = tabla(a, '2. Grupo de proveedor')
    total = tabla(a, '1. Total')
    deuda = tabla(a, '4. Deuda con EEFF')
    medios = tabla(s, '2')
    tasas = tabla(s, '5')
    fondeo = tabla(s, '11')
    bancos = tabla(s, '10')
    grupos = []
    for i in range(7):
        nombre = grupo[4+i][0].strip()
        # La hoja de medios ordena los grupos de otra manera: resolver por etiqueta.
        fila_media = next(j+1 for j, r in enumerate(medios)
                          if r[1] and str(r[1]).strip().lower() == nombre.lower())
        n = serie(grupo, 25, 26+i, 1)
        nominal = serie(grupo, 4, 5+i, 1)
        mora = serie(grupo, 35, 36+i, 1)
        medio = serie(medios, 10, fila_media, 2)
        tasa_filas = {'Fintech': 13, 'Cooperativas y mutuales': 12,
                      'Venta de electrodomésticos': 15, 'Resto': 14}
        tasa = serie(tasas, 11, tasa_filas[nombre], 2) if nombre in tasa_filas else {}
        for m in sorted(n):
            if '2019-01' <= m <= '2026-07':
                grupos.append(dict(fecha=m, grupo=nombre, deudores=int(n[m]),
                    saldo_nominal_millones=nominal[m],
                    saldo_real_billones=medio[m]*n[m]/1e6,
                    saldo_medio_real_miles=medio[m]*1000,
                    irregularidad_pct=mora[m]*100, tna_pct=tasa.get(m)))
    pnfc_n = serie(total, 16, 17, 1)
    pnfc_mora = serie(total, 22, 23, 1)
    exclusivos = serie(deuda, 15, 17, 1)
    compartidos = serie(deuda, 15, 16, 1)
    banco_mora = serie(bancos, 5, 7, 2)
    banco_fondeo = serie(fondeo, 5, 8, 2)
    contexto = [dict(fecha=m, deudores_pnfc=pnfc_n[m], exclusivos_pnfc=exclusivos[m],
                     compartidos_pnfc=compartidos[m], exclusivos_pct=100*exclusivos[m]/pnfc_n[m],
                     irregularidad_pnfc_pct=100*pnfc_mora[m],
                     irregularidad_bancos_familias_pct=banco_mora.get(m),
                     fondeo_bancario_fintech_miles_millones=banco_fondeo.get(m))
                for m in sorted(pnfc_n) if '2019-01' <= m <= '2026-07']
    ff = tabla(s, '12')
    fideicomisos = []
    for c, etiqueta in enumerate(ff[4]):
        if c >= 2 and isinstance(ff[5][c], (int, float)):
            # El último trimestre es parcial (julio-agosto); no compararlo con trimestres completos.
            parcial = str(etiqueta).replace('T','') == 'III-26'
            fideicomisos.append(dict(periodo=str(etiqueta), parcial=parcial,
                monto_fintech_miles_millones=ff[5][c]*ff[11][c]/100,
                participacion_pct=ff[11][c]))
    # Control cruzado con el gráfico 4: saldos publicados vs reconstrucción mensual.
    g4 = tabla(s, '4')
    publicados = serie(g4, 5, 8, 2)
    # El XLSX rotula enero 2026 como enero 2025 en el gráfico 4.
    # PDF p. impresa 11 y anexo mensual permiten resolverlo. No se usa para construir la serie.
    if '2025-01' in publicados:
        publicados['2026-01'] = publicados.pop('2025-01')
    ft = {r['fecha']:r for r in grupos if r['grupo']=='Fintech'}
    errores = {m: abs(ft[m]['saldo_real_billones']-v) for m,v in publicados.items() if m in ft}
    assert max(errores.values()) < 0.000003, errores
    for r in contexto:
        assert r['exclusivos_pnfc']+r['compartidos_pnfc']==r['deudores_pnfc']
    assert ft['2026-07']['deudores']==7879324
    assert abs(ft['2026-07']['irregularidad_pct']-29.6)<1e-9
    salida = dict(grupos=grupos, contexto=contexto, fideicomisos=fideicomisos,
        metadata=dict(edicion='Noviembre de 2026', publicado='2026-11-26', corte='2026-07',
        consulta='2026-12-06', base_precios='Julio de 2026',
        fuentes=[dict(archivo=n,url=BASE+n,sha256=hashlib.sha256((ROOT/'data/raw'/n).read_bytes()).hexdigest())
                 for n in [SERIES,ANEXO]],
        linaje={'deudores':'Anexo, 2. Grupo de proveedor, filas 25-32',
                'irregularidad_pct':'Anexo, 2. Grupo de proveedor, filas 35-42; proporción multiplicada por 100',
                'saldo_real_billones':'Series, hoja 2, saldos medios en millones de julio 2026 × deudores del anexo / 1.000.000; control contra hoja 4',
                'tna_pct':'Series, hoja 5, filas 11-15; sólo cuatro grupos de OPNFC',
                'exclusivos':'Anexo, 4. Deuda con EEFF, filas 15-17 / total anexo, hoja 1, fila 17',
                'bancos':'Series, hoja 10, fila 7: sector privado familias; universo distinto',
                'fondeo':'Series, hoja 11, fila 8: stock; hoja 12, filas 6 y 12: flujo trimestral × participación / 100'},
        controles=dict(saldos_grafico4_max_error_billones=max(errores.values()),
                       meses_fintech=len(ft), reconciliacion_exclusivos=True,
                       incidencia_grafico4='Cabecera enero 2025 corresponde a enero 2026 según PDF p.11 y anexo; corregida sólo en control cruzado')))
    (ROOT/'data/series.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(salida['metadata']['controles'],ensure_ascii=False))


if __name__ == '__main__':
    construir()

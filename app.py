"""Crédito fintech en Argentina: tesis y actualización, en Dash/Plotly."""
from pathlib import Path
import json
import os
from urllib.parse import quote
import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, State, callback, dcc, html, dash_table

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT/'data/series.json').read_text(encoding='utf-8'))
GRUPOS = pd.DataFrame(DATA['grupos'])
CONTEXTO = pd.DataFrame(DATA['contexto'])
PERFILES = json.loads((ROOT/'data/perfiles.json').read_text(encoding='utf-8'))
FINTECH = GRUPOS[GRUPOS.grupo=='Fintech'].merge(CONTEXTO, on='fecha')
MESES = 'ene feb mar abr may jun jul ago sep oct nov dic'.split()
ACCENT, INK, MUTED, BLUE = '#f34b18', '#171c23', '#65707b', '#426982'
COLORES = {g: c for g,c in zip(GRUPOS.grupo.unique(),
           ['#78865c',ACCENT,'#7f76a5','#bd8a45',BLUE,'#667480','#a75e6a'])}
CONFIG = {'displaylogo':False,'responsive':True,'modeBarButtonsToRemove':['lasso2d','select2d']}
ICONOS = {
    'chart':'<path d="M3 3v18h18M7 15l4-5 4 3 6-7M17 6h4v4"/>',
    'people':'<circle cx="9" cy="7" r="3"/><path d="M3 21v-3a6 6 0 0 1 12 0v3M17 4a3 3 0 0 1 0 6M21 21v-3a6 6 0 0 0-4-5.65"/>',
    'wallet':'<path d="M20 8V5a2 2 0 0 0-2-2L5 6a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h15V8H5M20 11h-6v6h6M17 14h.01"/>',
    'percent':'<path d="m5 19 14-14"/><circle cx="7" cy="7" r="3"/><circle cx="17" cy="17" r="3"/>',
    'shield':'<path d="m12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6l8-3Z"/><path d="m8 12 3 3 5-6"/>',
    'bank':'<path d="m3 9 9-5 9 5H3ZM5 12v5M10 12v5M14 12v5M19 12v5M3 20h18"/>',
}


def icono(nombre, color=ACCENT):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONOS[nombre]}</svg>'
    return html.Img(src='data:image/svg+xml,'+quote(svg),alt='',className='line-icon')


def tema(titulo):
    if any(v in titulo.lower() for v in ['deudor','alcance','cliente','edad','mujeres']):return 'people'
    if any(v in titulo.lower() for v in ['irregular','calidad']):return 'shield'
    if any(v in titulo.lower() for v in ['tasa','tna','exclusivos']):return 'percent'
    if any(v in titulo.lower() for v in ['banc','banca','fondeo']):return 'bank'
    if any(v in titulo.lower() for v in ['saldo','volumen','deuda','fideicomiso']):return 'wallet'
    return 'chart'


def numero(v, d=1):
    return f'{v:,.{d}f}'.translate(str.maketrans(',.','.,'))


def mes(m):
    return f'{MESES[int(m[5:7])-1]} {m[:4]}'


def seleccionado(inicio, fin, tabla=FINTECH):
    if not inicio or not fin or inicio>fin:
        return tabla.iloc[:0].copy()
    return tabla[tabla.fecha.between(inicio,fin)].copy()


def estilo(fig, unidad='', barras=False):
    fig.update_layout(template='plotly_white',height=265,margin=dict(l=12,r=20,t=12,b=36),
        font=dict(family='Arial, Helvetica, sans-serif',size=12,color=INK),
        paper_bgcolor='white',plot_bgcolor='white',separators=',.',hovermode='closest' if barras else 'x unified',
        legend=dict(orientation='h',y=-.23,x=0,font=dict(size=11)),
        yaxis=dict(gridcolor='#e8e8e5',zerolinecolor='#c8cdd1',ticksuffix=unidad,automargin=True),
        xaxis=dict(showgrid=False,automargin=True),uirevision='fintech')
    if not barras:
        fig.update_xaxes(type='date',tickformat='%m/%Y',nticks=6)
    return fig


def linea(t, columnas, unidad='', quiebre=False):
    fig=go.Figure()
    for clave,nombre,color,divisor in columnas:
        x,y=[],[]
        for r in t.to_dict('records'):
            # Interrumpir la unión de puntos a ambos lados del cambio de umbral.
            if quiebre and r['fecha']=='2024-07':
                x.append('2024-06-15');y.append(None)
            x.append(r['fecha']+'-01')
            y.append(None if pd.isna(r[clave]) else r[clave]/divisor)
        fig.add_trace(go.Scatter(x=x,y=y,name=nombre,mode='lines+markers' if len(t)<3 else 'lines',
            line=dict(width=2.6,color=color),connectgaps=False,marker=dict(size=6),
            hovertemplate='%{y:,.2f}'+unidad+'<extra>'+nombre+'</extra>'))
    estilo(fig,unidad)
    if not any(v is not None for traza in fig.data for v in traza.y):
        fig.add_annotation(text='Sin datos publicados para este período',xref='paper',yref='paper',x=.5,y=.5,showarrow=False)
    fig.update_xaxes(tickformat='%Y' if len(t)>48 else '%m/%Y',nticks=8 if len(t)>48 else 6)
    if quiebre and not t.empty and t.fecha.min()<'2024-07'<=t.fecha.max():
        fig.add_vline(x='2024-07-01',line_dash='dot',line_color='#b7bcc2',line_width=1)
    return fig


def grafico(titulo, nota, fig, ancho=False, altura=265):
    return html.Section([html.Div([html.Span(icono(tema(titulo)),className='chart-icon'),
                         html.Div([html.H2(titulo),html.P(nota,className='chart-note')])],className='chart-heading'),
                         dcc.Graph(figure=fig,config=CONFIG,responsive=True,style={'height':f'{altura}px','width':'100%'})],className='panel wide' if ancho else 'panel')


def tarjeta(titulo, valor, contexto, cambio=None):
    return html.Div([html.Div([html.Span(icono(tema(titulo)),className='metric-icon'),html.Span(titulo,className='metric-label')],className='metric-top'),html.Div(valor,className='metric-value'),
        html.Div(contexto,className='metric-context'),html.Div(cambio or '',className='metric-comparison')],className='metric')


def tabla_datos(t, titulo='Consultar datos de esta vista'):
    return html.Details([html.Summary(titulo),
        dash_table.DataTable(data=t.round(4).to_dict('records'),
            columns=[{'name':c.replace('_',' '),'id':c} for c in t.columns],
            page_size=10,sort_action='native',style_table={'overflowX':'auto'},
            style_cell={'fontFamily':'Arial','fontSize':12,'padding':'9px','textAlign':'right'},
            style_header={'fontWeight':'bold','backgroundColor':'#f5f6f8'})])


def base_comparacion(fin, modo):
    d=pd.Period(fin,freq='M')-(12 if modo=='anual' else 1)
    return str(d)


def cambio(z, b, clave):
    if b is None or pd.isna(z[clave]) or pd.isna(b[clave]):return 'Sin base disponible'
    if b['fecha']<'2024-07'<=z['fecha']:
        return 'Sin comparación: cambio de umbral'
    if clave in ['irregularidad_pct','tna_pct']:
        return f'{numero(z[clave]-b[clave]):s} p.p. vs. {mes(b["fecha"])}'
    return f'{numero(100*(z[clave]/b[clave]-1))}% vs. {mes(b["fecha"])}' if b[clave] else 'Sin base disponible'


def panorama(t, modo):
    z=t.iloc[-1]; bm=base_comparacion(z.fecha,modo)
    bs=FINTECH[FINTECH.fecha==bm]
    b=bs.iloc[0] if not bs.empty and bm<z.fecha else None
    kpis=html.Div([
        tarjeta('Deudores fintech',numero(z.deudores/1e6,2)+' M','Personas y empresas',cambio(z,b,'deudores')),
        tarjeta('Saldo real', '$ '+numero(z.saldo_real_billones,2)+' B','Billones de pesos de jul 2026',cambio(z,b,'saldo_real_billones')),
        tarjeta('Cartera irregular',numero(z.irregularidad_pct)+'%','Porcentaje del saldo · más de 90 días',cambio(z,b,'irregularidad_pct')),
        tarjeta('Tasa nominal anual',numero(z.tna_pct)+'%' if pd.notna(z.tna_pct) else 'Sin dato','Préstamos personales',cambio(z,b,'tna_pct'))],className='metrics')
    return [kpis,html.Div([
        grafico('Alcance del crédito','Deudores · millones',linea(t,[('deudores','Fintech',ACCENT,1e6)],' M',True)),
        grafico('Volumen de financiamiento','Billones de pesos de julio de 2026',linea(t,[('saldo_real_billones','Fintech',ACCENT,1)],' B',True)),
        grafico('Calidad de la cartera','Saldo con atrasos superiores a 90 días · %',linea(t,[('irregularidad_pct','Fintech',ACCENT,1),('irregularidad_pnfc_pct','Total PNFC',BLUE,1)],'%',True)),
        grafico('Tasas de interés','TNA de préstamos personales · %',linea(t,[('tna_pct','Fintech',ACCENT,1)],'%'))],className='grid'),
        html.P('Julio de 2024: cambio en el umbral de reporte. El total PNFC incluye fintech.',className='footnote') if t.fecha.min()<'2024-07'<=t.fecha.max() else None,
        tabla_datos(t[['fecha','deudores','saldo_real_billones','saldo_medio_real_miles','irregularidad_pct','tna_pct']])]


def composicion(categorias, series, unidad='%'):
    fig=go.Figure()
    for nombre,valores,color in series:
        fig.add_trace(go.Bar(y=categorias,x=valores,name=nombre,orientation='h',marker_color=color,
            text=[numero(v)+unidad for v in valores],textposition='inside',insidetextanchor='middle',
            hovertemplate='%{y}: %{x:,.1f}'+unidad+'<extra>'+nombre+'</extra>'))
    estilo(fig,'',True)
    fig.update_layout(barmode='stack',bargap=.55)
    fig.update_xaxes(ticksuffix=unidad,range=[0,100] if unidad=='%' else None)
    fig.update_yaxes(showgrid=False,autorange='reversed')
    return fig


def participacion_datos(t):
    # Las carteras por grupo son sumables; los deudores entre grupos se superponen.
    total=GRUPOS.groupby('fecha').saldo_nominal_millones.sum()
    q=t[['fecha','saldo_nominal_millones']].copy()
    q['saldo_total_pnfc_millones']=q.fecha.map(total)
    q['participacion_saldo_pnfc_pct']=100*q.saldo_nominal_millones/q.saldo_total_pnfc_millones
    return q


def participacion(t):
    q=participacion_datos(t);z=q.iloc[-1]
    perfil=PERFILES['mercado']
    fig=composicion(['Créditos vigentes','Saldo de crédito'],[
        ('Fintech',[perfil['creditos_pct'],perfil['saldo_pct']],ACCENT),
        ('Resto del sistema',[100-perfil['creditos_pct'],100-perfil['saldo_pct']],BLUE)])
    return [html.Div([
        tarjeta('Saldo fintech / PNFC',numero(z.participacion_saldo_pnfc_pct)+'%',mes(z.fecha)+' · BCRA'),
        tarjeta('Créditos / sistema',numero(perfil['creditos_pct'],0)+'%','Cámara/ITBA · febrero de 2026'),
        tarjeta('Saldo / sistema',numero(perfil['saldo_pct'])+'%','Cámara/ITBA · febrero de 2026'),
        tarjeta('Créditos fintech',numero(perfil['creditos_millones'])+' M','Vigentes · Cámara/ITBA · feb 2026')],className='metrics'),
        html.Div([
            grafico('Participación en el saldo PNFC','BCRA · saldo fintech / saldo de todos los proveedores no financieros',
                linea(q,[('participacion_saldo_pnfc_pct','Fintech / PNFC',ACCENT,1)],'%',True)),
            grafico('Participación en el sistema financiero','Cámara/ITBA · febrero de 2026 · porcentajes publicados',fig)],className='grid'),
        html.P('PNFC y sistema financiero son universos distintos. La participación de créditos mide operaciones vigentes, no personas. No se suman deudores entre proveedores. El perfil Cámara/ITBA conserva su fecha y no responde al filtro mensual.',className='footnote'),
        tabla_datos(q),tabla_datos(pd.DataFrame([perfil]),'Datos de participación Cámara/ITBA')]


def geografia():
    q=pd.DataFrame(PERFILES['geografia']['provincias']).sort_values('penetracion_pct')
    fig=go.Figure(go.Bar(x=q.penetracion_pct,y=q.provincia,orientation='h',
        marker_color=[ACCENT if v>=14 else BLUE for v in q.penetracion_pct],
        text=[numero(v,0)+'%' for v in q.penetracion_pct],textposition='outside',cliponaxis=False,
        customdata=q[['deudores_miles']],hovertemplate='%{y}: %{x:.0f}% de población de 15+<br>%{customdata[0]:,.0f} mil deudores<extra></extra>'))
    estilo(fig,'',True)
    fig.update_layout(height=720,margin=dict(l=12,r=45,t=24,b=35),showlegend=False)
    fig.update_xaxes(range=[0,26],ticksuffix='%',gridcolor='#e8e8e5',showgrid=True)
    fig.update_yaxes(showgrid=False)
    fig.add_vline(x=14,line_dash='dot',line_color=MUTED,annotation_text='Total país: 14%',annotation_position='top right')
    return [html.Div([
        tarjeta('Acceso al crédito fintech','14%','Población de 15 años o más'),
        tarjeta('Mayor penetración','San Luis','22% · porcentaje publicado'),
        tarjeta('Jurisdicciones','24','23 provincias y Ciudad de Buenos Aires'),
        tarjeta('Fecha del corte','jun 2023','BCRA · informe diciembre de 2023')],className='metrics'),
        grafico('Acceso al crédito fintech por provincia','Junio de 2023 · deudores personas humanas / población de 15 años o más · %',fig,True,720),
        html.P('Corte histórico independiente de los filtros mensuales. Fuente: BCRA, informe PNFC de diciembre de 2023, cuadro 5. Porcentajes y cantidades en miles publicados, redondeados a enteros. La localización excluye deudores sin residencia identificada. Naranja: igual o superior al total nacional; azul: inferior.',className='footnote'),
        tabla_datos(q)]


def exclusividad_mensual(inicio,fin):
    q=pd.DataFrame(PERFILES['exclusividad_mensual'])
    return seleccionado(inicio,fin,q)


def inclusion(t):
    z=t.iloc[-1]
    exclusivos=exclusividad_mensual(t.fecha.min(),t.fecha.max())
    edades=go.Figure()
    for nombre,valores,color in [('Fintech',[22.6,28.1,39.0,10.4],ACCENT),
                                 ('Entidades financieras',[11.2,20.4,39.8,28.5],BLUE)]:
        edades.add_trace(go.Bar(y=['18–29','30–39','40–59','60+'],x=valores,name=nombre,orientation='h',
            marker_color=color,text=[numero(v)+'%' for v in valores],textposition='outside',cliponaxis=False,
            hovertemplate='%{y} años: %{x:.1f}%<extra>'+nombre+'</extra>'))
    estilo(edades,'',True)
    edades.update_layout(barmode='group',bargap=.24,margin=dict(l=12,r=25,t=8,b=42),
                         legend=dict(orientation='h',y=-.2,x=0,font=dict(size=10)))
    edades.update_xaxes(range=[0,48],ticksuffix='%',showgrid=True,gridcolor='#e8e8e5')
    edades.update_yaxes(autorange='reversed',showgrid=False)
    return [html.Div([
        tarjeta('PNFC sin deuda bancaria',numero(z.exclusivos_pnfc/1e6,2)+' M',mes(z.fecha)+' · todos los PNFC'),
        tarjeta('Exclusivos sobre PNFC',numero(z.exclusivos_pct)+'%','Sin crédito de entidades financieras'),
        tarjeta('Clientes fintech exclusivos', '2,3 M','Cámara/ITBA · febrero de 2026'),
        tarjeta('Mujeres en fintech','53,2%','Cámara/ITBA · febrero de 2026')],className='metrics'),
        html.Div([
            grafico('Crédito fuera de la banca','Todos los PNFC · deudores sin asistencia de entidades financieras',linea(t,[('exclusivos_pct','Exclusivos / total PNFC',BLUE,1)],'%',True)),
            grafico('Perfil por edad en fintech','Cámara/ITBA · febrero de 2026 · clientes por edad',edades),
            grafico('Clientes fintech por género','Cámara/ITBA · febrero de 2026 · composición publicada',
                composicion(['Clientes fintech'],[(g['genero'],[g['porcentaje']],c) for g,c in zip(PERFILES['genero'],[ACCENT,BLUE])])),
            grafico('Evolución de clientes exclusivos y compartidos','Cámara/ITBA · mar 2024–feb 2026 · millones de personas · período filtrado',
                linea(exclusivos,[('exclusivos_millones','Exclusivos',ACCENT,1),('compartidos_millones','Compartidos',BLUE,1)],' M'))],className='grid'),
        html.P('La serie mensual BCRA corresponde al total PNFC. Género y edad corresponden a Cámara/ITBA en febrero de 2026 y mantienen su fecha. La evolución de exclusivos y compartidos responde al filtro mensual, dentro de marzo de 2024–febrero de 2026. Exclusivos: sin deuda en entidades financieras; compartidos: también tienen deuda en ellas. Las cantidades están redondeadas.',className='footnote'),
        tabla_datos(t[['fecha','deudores_pnfc','exclusivos_pnfc','compartidos_pnfc','exclusivos_pct']]),
        tabla_datos(exclusivos,'Datos mensuales de clientes fintech · Cámara/ITBA')]


def proveedores(t, elegidos):
    fecha=t.iloc[-1].fecha
    elegidos=elegidos or []
    g=GRUPOS[(GRUPOS.fecha==fecha)&GRUPOS.grupo.isin(elegidos)]
    if g.empty:return [html.Div('Seleccioná al menos un proveedor para comparar.',className='empty')]
    paneles=[]
    nombres={'Cooperativas y mutuales':'Coop. y mutuales','Otras emisoras de tarjetas de crédito':'Otras emisoras TC',
             'Otras cadenas de comercios':'Otras cadenas','Venta de electrodomésticos':'Electrodomésticos'}
    for clave,titulo,unidad,divisor in [
        ('deudores','Alcance por proveedor',' M',1e6),
        ('saldo_medio_real_miles','Deuda media por deudor',' mil $',1),
        ('irregularidad_pct','Irregularidad por proveedor','%',1),
        ('tna_pct','TNA de préstamos personales','%',1)]:
        q=g.dropna(subset=[clave]).sort_values(clave)
        fig=go.Figure(go.Bar(x=q[clave]/divisor,y=[nombres.get(v,v) for v in q.grupo],orientation='h',
            marker_color=[COLORES[v] for v in q.grupo],text=[numero(v/divisor)+unidad for v in q[clave]],
            textposition='outside',textangle=0,cliponaxis=False,hovertemplate='%{y}: %{x:,.2f}'+unidad+'<extra></extra>'))
        estilo(fig,'',True);fig.update_xaxes(rangemode='tozero',ticksuffix=unidad,
            range=[0,float((q[clave]/divisor).max())*1.25] if not q.empty else None)
        paneles.append(grafico(titulo,mes(fecha)+(' · sólo grupos con TNA publicada' if clave=='tna_pct' else ' · pesos de julio 2026' if clave=='saldo_medio_real_miles' else ''),fig))
    return [html.Div(paneles,className='grid'),html.P('Una persona puede tener deuda con más de un grupo: los deudores no se suman. Los grupos no son carteras equivalentes por perfil, monto o tipo de crédito.',className='footnote'),tabla_datos(g)]


def fondeo(t):
    ff=pd.DataFrame(DATA['fideicomisos'])
    # Trimestres completos contenidos en la selección mensual. El parcial se excluye explícitamente.
    romanos={'IT':1,'IIT':2,'IIIT':3,'IVT':4}
    def limites(p):
        q,y=p.split('-');n=romanos[q.replace('T','')+'T'];return f'20{y}-{3*n-2:02d}',f'20{y}-{3*n:02d}'
    q=ff[ff.periodo.map(lambda p:limites(p)[0]>=t.fecha.min() and limites(p)[1]<=t.fecha.max()) & ~ff.parcial]
    fig=go.Figure(go.Bar(x=q.periodo,y=q.monto_fintech_miles_millones,marker_color=ACCENT,
        hovertemplate='%{x}: $ %{y:,.1f} mil M<extra></extra>'))
    estilo(fig,'',True)
    if q.empty:fig.add_annotation(text='No hay trimestres completos en la selección',showarrow=False)
    return [html.Div([
        grafico('Financiamiento bancario a fintech','Stock de deuda · miles de millones de pesos de julio de 2026',
            linea(t,[('fondeo_bancario_fintech_miles_millones','Deuda con EEFF',BLUE,1)],'')),
        grafico('Fideicomisos emitidos por fintech','Flujo trimestral · miles de millones de pesos de agosto de 2026',fig)],className='grid'),
        html.P('Deuda bancaria: stock mensual. Fideicomisos: emisiones de trimestres completos, disponibles desde 2021.',className='footnote'),
        tabla_datos(q,'Datos de emisiones de fideicomisos'),tabla_datos(t[['fecha','fondeo_bancario_fintech_miles_millones']],'Datos de financiamiento bancario')]


app=Dash(__name__,title='Crédito fintech en Argentina',assets_folder=str(ROOT/'assets'))
server=app.server
fechas=FINTECH.fecha.tolist()
opciones=[{'label':mes(m),'value':m} for m in fechas]
app.layout=html.Main([
    html.Header([html.Div([html.Span(icono('chart'),className='brand-symbol'),html.Div([
        html.H1('Crédito fintech en Argentina'),html.P('José Ignacio González Cabañas',className='subtitle')])],className='brand'),
        html.Div('Datos a julio de 2026',className='edition')],className='appbar'),
    dcc.Tabs(id='vista',value='panorama',children=[dcc.Tab(label=n,value=v) for n,v in [
        ('Evolución del mercado','panorama'),('Participación','participacion'),('Inclusión y clientes','inclusion'),('Geografía','geografia'),('Comparación entre PNFC','proveedores'),('Fondeo','fondeo')]],className='tabs'),
    html.Div([
        html.Div([html.Label('Desde',htmlFor='desde'),dcc.Dropdown(id='desde',options=opciones,value=fechas[0],clearable=False)],id='desde-control',className='control'),
        html.Div([html.Label('Hasta',htmlFor='hasta',id='hasta-label'),dcc.Dropdown(id='hasta',options=opciones,value=fechas[-1],clearable=False)],id='hasta-control',className='control'),
        html.Div([html.Label('Variación de indicadores',htmlFor='comparacion'),dcc.Dropdown(id='comparacion',options=[
            {'label':'Interanual','value':'anual'},{'label':'Mensual','value':'mensual'}],value='anual',clearable=False)],id='comparacion-control',className='control comparison'),
        html.Button('Restablecer',id='reset',n_clicks=0),html.Button('Descargar CSV',id='descargar',n_clicks=0),dcc.Download(id='archivo')],className='filters'),
    html.Div([html.Label('Proveedores no financieros de crédito a comparar',htmlFor='grupos'),dcc.Dropdown(id='grupos',options=list(GRUPOS.grupo.unique()),
        value=['Fintech','Cooperativas y mutuales','Otras emisoras de tarjetas de crédito'],multi=True)],id='grupos-control',className='group-filter',style={'display':'none'}),
    html.Div(id='alcance',className='scope'),
    dcc.Loading(html.Div(id='contenido'),type='dot',color=ACCENT),
    html.Details([html.Summary('Fuentes y definiciones'),html.Div([
        html.P('Fintech refiere al grupo de proveedores no financieros de crédito digitales del BCRA. La edición completa de noviembre de 2026 se usa para toda la historia; puede revisar las cifras de la tesis.'),
        html.P('En julio de 2024 el umbral de deuda reportada pasó de $1.000 a $25.000. Las líneas se interrumpen en ese punto y se omiten variaciones que atraviesen el cambio. La historia también refleja cambios de reportantes y clasificación.'),
        html.Ul([html.Li(html.A('BCRA · informe y anexos de noviembre de 2026',href='https://www.bcra.gob.ar/publicaciones/informe-de-proveedores-no-financieros-de-credito-primer-semestre-2026/',target='_blank')),
            html.Li(html.A('Cámara Argentina Fintech / ITBA · informe mayo de 2026',href='https://camarafintech.org/wp-content/uploads/2026/05/Informe-Credito-Fintech-mayo-2026.pdf',target='_blank')),
            html.Li(html.A('BCRA · geografía, cuadro 5, diciembre de 2023',href=PERFILES['geografia']['fuente'],target='_blank')),
            html.Li(html.A('ITBA · catálogo de informes',href='https://www.itba.edu.ar/informe-fintech/',target='_blank')),
            html.Li(html.A('Cámara Fintech · presentación al Congreso, septiembre de 2026',href='https://camarafintech.org/credito-fintech-presentacion-congreso/',target='_blank'))]),
        html.P('Catálogo ITBA consultado el 6 de diciembre de 2026: la última edición enlazada es mayo de 2026 (Q1 2026). La Cámara publicó material posterior en agosto y septiembre, con otras coberturas; se conserva como contexto y no se empalma con las series.'),
        html.P('Saldo real: saldo medio publicado por grupo × deudores del mismo grupo y mes. Irregularidad: situaciones 3 a 5, medida sobre saldos. TNA: promedio informado; el texto metodológico la pondera por préstamos otorgados en el mes y la nota del gráfico la describe ponderada por saldos. Se conserva esa diferencia de formulación; no se interpreta como CFT ni costo de fondeo.'),
        html.P('CSV: exporta la vista activa y sus filtros. En inclusión y participación se descargan tanto las series mensuales como los perfiles Cámara/ITBA, con fechas y universos separados. Geografía exporta el corte provincial de junio de 2023. En fondeo se incluyen ambos instrumentos con período, tipo y base de precios separados.'),
        html.P('El perfil Cámara/ITBA corresponde a 38 empresas, incluidas algunas con licencia bancaria. Su cobertura difiere del grupo fintech BCRA y de las ediciones usadas en la tesis. No se empalman esos perfiles. Los porcentajes por edad pueden sumar 100,1% por redondeo.'),
        html.P('Los saldos de financiamiento bancario son stocks; las emisiones de fideicomisos son flujos. Se muestran con sus bases de precios respectivas y sin sumarlos. El trimestre parcial julio–agosto de 2026 se excluye de las emisiones.'),
        html.P('No se presentan estimaciones causales ni un indicador de personas incorporadas por primera vez al crédito. Fecha de consulta de fuentes: 6 de diciembre de 2026.')])]),
    html.Footer('Fuentes: BCRA y Cámara Argentina Fintech / ITBA')],className='app')


@callback(Output('desde','value'),Output('hasta','value'),Output('comparacion','value'),Output('grupos','value'),Input('reset','n_clicks'),prevent_initial_call=True)
def reset(_):
    return fechas[0],fechas[-1],'anual',['Fintech','Cooperativas y mutuales','Otras emisoras de tarjetas de crédito']


@callback(Output('contenido','children'),Output('alcance','children'),
    Output('grupos-control','style'),Output('comparacion-control','style'),Output('desde-control','style'),Output('hasta-label','children'),Output('hasta-control','style'),
    Input('vista','value'),Input('desde','value'),Input('hasta','value'),Input('comparacion','value'),Input('grupos','value'))
def actualizar(vista,inicio,fin,modo,elegidos):
    t=seleccionado(inicio,fin)
    grupos_style={'display':'block' if vista=='proveedores' else 'none'}
    comparacion_style={'display':'block' if vista=='panorama' else 'none'}
    desde_style={'display':'none' if vista in ['proveedores','geografia'] else 'block'}
    hasta_style={'display':'none' if vista=='geografia' else 'block'}
    if vista=='geografia':
        return geografia(),'Corte provincial · junio de 2023',grupos_style,comparacion_style,desde_style,'Hasta',hasta_style
    hasta_label='Mes' if vista=='proveedores' else 'Hasta'
    if vista=='proveedores':
        t=seleccionado(fin,fin)
    if t.empty:return html.Div('Elegí un período válido.',className='empty'),'Sin datos',grupos_style,comparacion_style,desde_style,hasta_label,hasta_style
    vistas={'panorama':lambda:panorama(t,modo),'inclusion':lambda:inclusion(t),
            'proveedores':lambda:proveedores(t,elegidos),'fondeo':lambda:fondeo(t),'participacion':lambda:participacion(t)}
    scope=mes(fin) if vista=='proveedores' else f'{mes(inicio)} — {mes(fin)}'
    return vistas[vista](),scope,grupos_style,comparacion_style,desde_style,hasta_label,hasta_style


def exportar(vista,inicio,fin,elegidos):
    if vista=='geografia':
        return pd.DataFrame(PERFILES['geografia']['provincias']).assign(fecha='2023-06',universo='Fintech BCRA · personas humanas de 15+')
    if vista=='proveedores':
        return GRUPOS[(GRUPOS.fecha==fin)&GRUPOS.grupo.isin(elegidos or [])].copy()
    t=seleccionado(inicio,fin)
    if t.empty:return pd.DataFrame()
    if vista=='participacion':
        q=participacion_datos(t).assign(universo='Fintech / PNFC BCRA')
        perfil=pd.DataFrame([PERFILES['mercado']]).assign(universo='Fintech / sistema financiero · Cámara/ITBA')
        return pd.concat([q,perfil],ignore_index=True)
    if vista=='inclusion':
        q=t[['fecha','deudores_pnfc','exclusivos_pnfc','compartidos_pnfc','exclusivos_pct']].assign(universo='Total PNFC BCRA')
        perfiles=pd.DataFrame(PERFILES['genero']+PERFILES['edades']).assign(fecha='2026-02',universo='Fintech Cámara/ITBA')
        mensual=exclusividad_mensual(inicio,fin).assign(universo='Fintech Cámara/ITBA · serie mensual')
        return pd.concat([q,perfiles,mensual],ignore_index=True)
    if vista=='fondeo':
        mensual=t[['fecha','fondeo_bancario_fintech_miles_millones']].rename(columns={'fecha':'periodo','fondeo_bancario_fintech_miles_millones':'miles_millones_pesos'})
        mensual=mensual.assign(instrumento='Deuda bancaria (stock)',base_precios='2026-07')
        ff=pd.DataFrame(DATA['fideicomisos'])
        romanos={'IT':1,'IIT':2,'IIIT':3,'IVT':4}
        def dentro(p):
            q,y=p.split('-');n=romanos[q.replace('T','')+'T']
            return inicio<=f'20{y}-{3*n-2:02d}' and f'20{y}-{3*n:02d}'<=fin
        ff=ff[ff.periodo.map(dentro)&~ff.parcial].rename(columns={'monto_fintech_miles_millones':'miles_millones_pesos'})
        ff=ff.assign(instrumento='Fideicomisos (flujo trimestral)',base_precios='2026-08')
        return pd.concat([mensual,ff[['periodo','miles_millones_pesos','instrumento','base_precios']]],ignore_index=True)
    return t[['fecha','grupo','deudores','saldo_real_billones','saldo_medio_real_miles','irregularidad_pct','tna_pct']]


@callback(Output('archivo','data'),Input('descargar','n_clicks'),State('vista','value'),State('desde','value'),State('hasta','value'),State('grupos','value'),prevent_initial_call=True)
def descargar(_,vista,inicio,fin,elegidos):
    t=exportar(vista,inicio,fin,elegidos)
    return dcc.send_string('\ufeff'+t.to_csv(index=False),f'credito_fintech_geografia_2023-06.csv' if vista=='geografia' else f'credito_fintech_{vista}_{inicio}_{fin}.csv')


if __name__=='__main__':
    app.run(host='127.0.0.1',port=int(os.environ.get('PORT',8056)),debug=False)

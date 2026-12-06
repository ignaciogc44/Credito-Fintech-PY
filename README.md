# Crédito fintech en Argentina

## Ver online

[Crédito fintech en Argentina](https://credito-fintech.onrender.com/) · Alojado en el plan gratuito de Render.

Aplicación interactiva para analizar la evolución del crédito fintech en Argentina, su alcance, la calidad de cartera y sus fuentes de financiamiento. Desarrollada en Python, Dash y Plotly a partir de la investigación de José Ignacio González Cabañas sobre crédito fintech e inclusión financiera entre 2019 y 2024.

La serie mensual abarca **enero de 2019 a julio de 2026**, utilizando la edición del BCRA publicada en noviembre de 2026. El perfil de clientes utiliza el informe ITBA / Cámara Argentina Fintech de mayo de 2026, con datos a febrero.

![Tablero de crédito fintech](docs/tablero.png)

## Vistas

- **Evolución del mercado:** deudores, saldo real, irregularidad y tasas, con variaciones mensuales o interanuales.
- **Inclusión y clientes:** acceso al crédito fuera de la banca y comparación del perfil etario fintech con entidades financieras.
- **Comparar proveedores:** alcance, deuda media, irregularidad y tasas de los grupos seleccionados.
- **Fondeo:** financiamiento bancario y emisiones de fideicomisos financieros.

Los filtros permiten seleccionar el período y los proveedores. Cada vista incluye consulta de los datos y descarga CSV. La aplicación abre con toda la historia disponible.

## Instalación y ejecución

Requiere Python 3.10 o posterior.

```bash
python -m venv .venv
```

Activar el entorno en Windows:

```powershell
.venv\Scripts\Activate.ps1
```

En Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar las dependencias y ejecutar:

```bash
python -m pip install -r requirements.txt
python app.py
```

Abrir [localhost:8056](http://127.0.0.1:8056). La variable `PORT` permite cambiar el puerto. En Windows también se puede usar `abrir_tablero.cmd`, con las dependencias instaladas. Para un servidor WSGI, el punto de entrada es `app:server`.

## Datos y metodología

- [BCRA: Informe de Proveedores No Financieros de Crédito, noviembre de 2026](https://www.bcra.gob.ar/publicaciones/informe-de-proveedores-no-financieros-de-credito-primer-semestre-2026/).
- [ITBA / Cámara Argentina Fintech: Informe de Crédito Fintech, mayo de 2026](https://camarafintech.org/wp-content/uploads/2026/05/Informe-Credito-Fintech-mayo-2026.pdf).

Los archivos originales se conservan en `data/raw`. El archivo `data/series.json` contiene la base preparada, sus fuentes y controles. La aplicación funciona sin conexión utilizando esa base.

Para reconstruir los datos y ejecutar los controles:

```bash
python preparar_datos.py
python validar.py
```

En julio de 2024 cambió el umbral de deuda reportada. La visualización señala esa discontinuidad y omite variaciones que la atraviesan. Los indicadores BCRA e ITBA tienen coberturas diferentes y se presentan con sus fechas y definiciones propias.

Las definiciones, transformaciones y límites de comparabilidad están documentados en [Metodología](docs/metodologia.md).

## Estructura

```text
app.py                Aplicación Dash y gráficos Plotly
preparar_datos.py      Procesamiento de fuentes BCRA
validar.py            Controles de datos y aplicación
assets/               Estilos
data/                Base preparada y fuentes originales
docs/                Metodología y vista del tablero
qa/                  Revisión visual
```

## Revisión visual

Con Node.js y la aplicación en ejecución:

```bash
npm install
npx playwright install chromium
npm run test:visual
```

La revisión comprueba las cuatro vistas, la descarga CSV, el inicio en 2019 y la presentación móvil. `BASE_URL` permite indicar otra dirección local; `CHROME_PATH`, un ejecutable de Chrome existente. Las capturas y dependencias locales no se versionan.

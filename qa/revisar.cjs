const {chromium}=require('playwright');
const path=require('node:path');
const fs=require('node:fs');
const capturas=path.join(__dirname,'capturas');
fs.mkdirSync(capturas,{recursive:true});
(async()=>{
 const browser=await chromium.launch({...(process.env.CHROME_PATH?{executablePath:process.env.CHROME_PATH}:{}),headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1360,height:1020}});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  async function listo(titulo,cantidad){
   await page.getByRole('heading',{name:titulo,exact:true}).waitFor({timeout:45000});
   await page.waitForFunction(n=>{
    const g=[...document.querySelectorAll('#contenido .js-plotly-plot')];
    return g.length===n && g.every(e=>e._fullLayout && e.querySelector('.main-svg') &&
      e.getBoundingClientRect().height>100 && getComputedStyle(e).visibility==='visible') &&
      !document.querySelector('[data-dash-is-loading="true"]');
   },cantidad,{timeout:45000});
   await page.waitForTimeout(300);
  }
  await page.goto(process.env.BASE_URL || 'http://127.0.0.1:8056');
  await page.locator('.metric-value').first().waitFor({timeout:45000});
  await listo('Alcance del crédito',4);
  if(!(await page.locator('#desde').innerText()).includes('ene 2019'))throw Error('La apertura no muestra toda la historia');
  await page.screenshot({path:capturas+'/panorama.png',fullPage:true});
  for(const name of ['Participación','Inclusión y clientes','Geografía','Comparación entre PNFC','Fondeo']){
   await page.getByText(name,{exact:true}).click();
   await listo(({'Participación':'Participación en el saldo PNFC','Geografía':'Acceso al crédito fintech por provincia','Inclusión y clientes':'Crédito fuera de la banca','Comparación entre PNFC':'Alcance por proveedor','Fondeo':'Financiamiento bancario a fintech'}[name]),name==='Geografía'?1:['Comparación entre PNFC','Inclusión y clientes'].includes(name)?4:2);
   await page.screenshot({path:capturas+'/'+({'Participación':'participacion','Geografía':'geografia','Inclusión y clientes':'inclusion','Comparación entre PNFC':'proveedores','Fondeo':'fondeo'}[name])+'.png',fullPage:true});
  }
  await page.getByText('Evolución del mercado',{exact:true}).click();
  await listo('Alcance del crédito',4);
  const download=page.waitForEvent('download');
  await page.getByRole('button',{name:'Descargar CSV',exact:true}).click();
  const file=await download; if(!file.suggestedFilename().includes('panorama'))throw Error('Descarga fuera de vista');
  await page.setViewportSize({width:390,height:844});
  await listo('Alcance del crédito',4);
  await page.screenshot({path:capturas+'/mobile.png',fullPage:true});
  const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2);
  if(overflow)throw Error('Desborde horizontal móvil');
  if(errors.length)throw Error(errors.join('\n'));
  console.log('Seis vistas renderizadas, descarga CSV y móvil sin desborde ni errores JavaScript.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

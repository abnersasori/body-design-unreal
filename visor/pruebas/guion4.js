const T=new URLSearchParams(location.search).get('t')||'solas',S=document.getElementById('SALIDA'),$=i=>document.getElementById(i),di=t=>S.textContent+=t+'\n';
const esp=(f,n=4000)=>new Promise(async(ok,no)=>{for(let k=0;k<n;k++){if(f())return ok();await new Promise(r=>setTimeout(r,20))}no(new Error('no llegó'))});
addEventListener('error',e=>di('ERROR '+e.message));
await esp(()=>window.READY===true,6000);
$('mlat').click(); await esp(()=>window.V&&window.V.ab,400); await new Promise(r=>setTimeout(r,1200));
if(T==='atlas')$('lvv').click();
di('valvas del atlas que siguen dibujándose: '+window.V.ALL.filter(p=>/leaflet of (mitral|tricuspid)/i.test(p.en)&&window.V.O.viscera.vis.some(v=>v[1]===p)).length);
$('lv').value=12;$('lv').dispatchEvent(new Event('input'));
const vi=window.V.ALL.find(p=>p.en==='Cavity of left ventricle');
if(T==='corte'){$('axis').value='x';$('axis').dispatchEvent(new Event('change'));$('cut').value=52;$('cut').dispatchEvent(new Event('input'))}
else{for(const k of ['viscera','arteria','vena','hueso','nervio','union','fascia','reconstruido'])window.V.O[k].on=false;
 window.V.O.musculo.on=T==='atlas'||T==='papilar';}
window.V.pick(null);window.V.goTo(vi.box,null,T==='corte'?1.5:1.25);
await new Promise(r=>setTimeout(r,2000));
if(T==='cerrada'||T==='atlas')await esp(()=>window.V.qa>1e-4,4000);else if(T!=='corte')await esp(()=>window.V.qm>1e-4,4000);
di('apertura mitral: '+window.V.ab[0].toFixed(2)+' | tricúspide: '+window.V.ab[1].toFixed(2));
await new Promise(r=>setTimeout(r,100));document.title='LISTO';

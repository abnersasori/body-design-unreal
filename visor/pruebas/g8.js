const S=document.getElementById('SALIDA'),$=i=>document.getElementById(i),di=t=>S.textContent+=t+' // ';
addEventListener('error',e=>di('ERROR '+e.message));addEventListener('unhandledrejection',e=>di('RECHAZO '+e.reason));
const esp=(f,n=4000)=>new Promise(async(ok,no)=>{for(let k=0;k<n;k++){if(f())return ok();await new Promise(r=>setTimeout(r,20))}no(new Error('tarde'))});
await esp(()=>window.READY===true);
const V=window.V,dib=()=>V.ALL.filter(p=>/leaflet of (mitral|tricuspid)/i.test(p.en)&&V.O.viscera.vis.some(v=>v[1]===p)).length;
$('mlat').click();await esp(()=>V.ab);await new Promise(r=>setTimeout(r,1200));
di('LATIDO: valvas nuevas '+V.VLV.o.visible+', valvas del atlas dibujadas '+dib());
$('lvv').click();await new Promise(r=>setTimeout(r,500));
di('botón pulsado: nuevas '+V.VLV.o.visible+', del atlas '+dib());
const m=[];for(let k=0;k<200;k++){m.push([V.ab[0],V.qm,V.qa]);await new Promise(r=>setTimeout(r,17))}
const pr=a=>a.length?(a.reduce((x,y)=>x+y,0)/a.length).toFixed(2):'-';
di('entrando sangre '+pr(m.filter(x=>x[1]>1e-4).map(x=>x[0]))+' en '+m.filter(x=>x[1]>1e-4).length+' medidas');
di('expulsando '+pr(m.filter(x=>x[2]>1e-4).map(x=>x[0]))+' en '+m.filter(x=>x[2]>1e-4).length);
di('FIN');document.title='L';

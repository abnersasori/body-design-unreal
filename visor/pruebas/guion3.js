// Medida fiable: se toma dentro del propio bucle de dibujo, no con un reloj aparte.
const S=document.getElementById('SALIDA'),$=i=>document.getElementById(i),di=t=>S.textContent+=t+'\n';
const esp=(f,n=4000)=>new Promise(async(ok,no)=>{for(let k=0;k<n;k++){if(f())return ok();await new Promise(r=>setTimeout(r,20))}no(new Error('no llegó'))});
addEventListener('error',e=>di('ERROR '+e.message));
await esp(()=>window.READY===true,6000);
$('mlat').click(); await esp(()=>window.V&&window.V.ab,400);
$('lv').value=100;$('lv').dispatchEvent(new Event('input'));            // a velocidad real
const v=[];await new Promise(ok=>{const f=()=>{v.push([window.V.ab[0],window.V.ab[1],window.V.qm,window.V.qa]);v.length<900?requestAnimationFrame(f):ok()};requestAnimationFrame(f)});
const pr=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:NaN,G=x=>(180/Math.PI*x*1.309).toFixed(0);
const lle=v.filter(x=>x[2]>1e-4),exp=v.filter(x=>x[3]>1e-4),qui=v.filter(x=>x[2]<=1e-4&&x[3]<=1e-4);
di(`${v.length} cuadros seguidos, a velocidad real`);
di(`mitral: de ${Math.min(...v.map(x=>x[0])).toFixed(2)} a ${Math.max(...v.map(x=>x[0])).toFixed(2)}`);
di(`  mientras entra sangre (${lle.length} cuadros): ${pr(lle.map(x=>x[0])).toFixed(2)} = ${G(pr(lle.map(x=>x[0])))} grados abierta`);
di(`  mientras expulsa     (${exp.length} cuadros): ${pr(exp.map(x=>x[0])).toFixed(2)} = ${G(pr(exp.map(x=>x[0])))} grados`);
di(`  entre medias         (${qui.length} cuadros): ${pr(qui.map(x=>x[0])).toFixed(2)}`);
di(`tricúspide, media: ${pr(v.map(x=>x[1])).toFixed(2)} contra ${pr(v.map(x=>x[0])).toFixed(2)} de la mitral`);
di(`¿abierta alguna vez mientras expulsa? ${exp.some(x=>x[0]>.1)?'SÍ, mal':'no'}`);
document.title='LISTO';

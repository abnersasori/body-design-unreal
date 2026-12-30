// Sirve el visor e inyecta el guion de prueba. Sin ventanas: Chrome va en modo headless.
import {createServer} from 'node:http';import {readFile} from 'node:fs/promises';import {extname,join,normalize} from 'node:path';
const RAIZ='@BODY_DESIGN_ROOT@/visor';
const T={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.json':'application/json','.css':'text/css','.png':'image/png','.wasm':'application/wasm'};
const PRUEBA=await readFile(process.argv[3],'utf8');
createServer(async(q,r)=>{try{const [u,qs]=decodeURIComponent(q.url).split('?');
 const f=join(RAIZ,normalize(u==='/'?'/index.html':u).replace(/^(\.\.[\/\\])+/,''));let b=await readFile(f);
 if(u==='/'||u.endsWith('index.html'))b=Buffer.from(String(b).replace('</body>',`<pre id="SALIDA" style="position:fixed;left:0;top:0;z-index:99;color:#fff;font:12px monospace;background:#000a;max-width:60ch;white-space:pre-wrap"></pre><script type="module">${PRUEBA}</script></body>`));
 r.writeHead(200,{'Content-Type':T[extname(f).toLowerCase()]||'application/octet-stream'});r.end(b)}catch(e){r.writeHead(404);r.end('no')}}).listen(+process.argv[2],'127.0.0.1',()=>console.log('listo'));

'use strict';
// Closed, localhost-only teaching lab. No external targets or browser automation.
const http = require('node:http');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const allowedCounts = new Set([100, 500, 1000]);
const key = crypto.randomBytes(32);
const sign = id => crypto.createHmac('sha256', key).update(id).digest('hex');
const equal = (a,b) => typeof a === 'string' && a.length === b.length && /^[0-9a-f]+$/.test(a) && crypto.timingSafeEqual(Buffer.from(a),Buffer.from(b));
function evaluate(count, protection) {
  if (!allowedCounts.has(count) || typeof protection !== 'boolean') throw Error('Invalid experiment settings');
  const seen = new Set();
  const stats = {attempted:0, counted:0, duplicate:0, invalid:0, ordinaryCounted:0};
  // Fixed local fixtures. 50 valid distinct events plus repeated events and invalid proofs.
  const accept = event => {
    stats.attempted++;
    if (protection && !equal(event.proof, sign(event.id))) {stats.invalid++;return 'invalid';}
    if (protection && seen.has(event.id)) {stats.duplicate++;return 'duplicate';}
    seen.add(event.id);stats.counted++;return 'counted';
  };
  for(let i=0;i<50;i++){const id='control-'+i;if(accept({id,proof:sign(id)})==='counted')stats.ordinaryCounted++;}
  for(let i=0;i<count;i++){
    const id=i%2===0?'control-0':'invalid-'+i;
    accept({id,proof:i%2===0?sign(id):'0'.repeat(64)});
  }
  return {...stats, rejected:stats.duplicate+stats.invalid, protection, synthetic:true, externalRequests:0};
}
const page = `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Local Integrity Lab</title><style>body{background:#101820;color:#eff6f5;font:16px system-ui;margin:0}main{max-width:850px;margin:auto;padding:24px}section{background:#1c2d36;border:1px solid #40545e;border-radius:12px;padding:18px;margin:16px 0}button,select{font:inherit;padding:10px;border-radius:8px}button{background:#55deb0;border:0;color:#08291e;font-weight:bold}label{display:block;margin:14px 0}pre{white-space:pre-wrap}canvas{width:100%;height:300px;background:#0b1319;border-radius:8px}small{color:#abc1ca}</style><main><h1>Local Integrity Lab</h1><p>Server-side verification of fixed synthetic engagement fixtures. No social-media traffic.</p><section><label>Test events <select id="n"><option>100</option><option>500</option><option selected>1000</option></select></label><label><input type="checkbox" id="p" checked> Enable signed-event checks and deduplication</label><button id="go">Run server experiment</button><pre id="out" aria-live="polite"></pre><canvas id="wall" aria-label="Synthetic event outcomes"></canvas><p><small>Green: counted. Orange: duplicate. Red: invalid proof. Outcomes are grouped, not chronological.</small></p></section><section><h2>Learning goals</h2><p>Compare unprotected and protected counts. Review signature validation, event deduplication, server input validation and false rejection of ordinary controls.</p><small>Illustrative fixtures only; these results do not measure a real platform's fraud detection accuracy.</small></section></main><script>const $=id=>document.getElementById(id);$('go').onclick=async()=>{try{$('go').disabled=true;const r=await fetch('/experiment',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({count:Number($('n').value),protection:$('p').checked})});if(!r.ok)throw Error('HTTP '+r.status);const x=await r.json();$('out').textContent=JSON.stringify(x,null,2);const c=$('wall'),g=c.getContext('2d');c.width=c.clientWidth;c.height=c.clientHeight;const cols=Math.ceil(Math.sqrt(x.attempted*c.width/c.height)),w=c.width/cols,h=c.height/Math.ceil(x.attempted/cols);for(let i=0;i<x.attempted;i++){g.fillStyle=i<x.counted?'#55deb0':i<x.counted+x.duplicate?'#e7ab62':'#f17777';g.fillRect(i%cols*w+1,Math.floor(i/cols)*h+1,Math.max(1,w-2),Math.max(1,h-2));}}catch(e){$('out').textContent=e.message}finally{$('go').disabled=false}};</script></html>`;
function createServer(){return http.createServer(async(req,res)=>{
  res.setHeader('Cache-Control','no-store');res.setHeader('X-Content-Type-Options','nosniff');res.setHeader('Referrer-Policy','no-referrer');res.setHeader('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'");
  const json=(code,body)=>{res.writeHead(code,{'Content-Type':'application/json; charset=utf-8'});res.end(JSON.stringify(body));};
  if(req.method==='GET'&&req.url==='/'){res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});return res.end(page);}
  if(req.method!=='POST'||req.url!=='/experiment')return json(404,{error:'Not found'});
  if(req.headers.origin && req.headers.origin!=='http://'+req.headers.host)return json(403,{error:'Origin rejected'});
  if(req.headers['content-type']!=='application/json')return json(415,{error:'JSON required'});
  try{let size=0,chunks=[];for await(const b of req){size+=b.length;if(size>1024){return json(413,{error:'Body too large'});}chunks.push(b);}const x=JSON.parse(Buffer.concat(chunks));if(!x||Array.isArray(x)||Object.keys(x).some(k=>!['count','protection'].includes(k)))throw Error('Invalid fields');return json(200,evaluate(x.count,x.protection));}catch{return json(400,{error:'Invalid experiment settings'});}
});}
async function selfTest(){const server=createServer();await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;let tests=0;try{const send=(body,headers={})=>fetch(base+'/experiment',{method:'POST',headers:{'Content-Type':'application/json',...headers},body:JSON.stringify(body)});assert.equal((await fetch(base)).status,200);tests++;for(const count of allowedCounts){for(const protection of [false,true]){const r=await send({count,protection});assert.equal(r.status,200);const x=await r.json();assert.equal(x.attempted,count+50);assert.equal(x.counted,protection?50:count+50);assert.equal(x.duplicate,protection?count/2:0);assert.equal(x.invalid,protection?count/2:0);assert.equal(x.ordinaryCounted,50);tests++;}}for(const body of [{count:1001,protection:true},{count:100,protection:'true'},{count:100,protection:true,target:'https://example.com'}]){assert.equal((await send(body)).status,400);tests++;}assert.equal((await send({count:100,protection:true},{Origin:'https://example.com'})).status,403);tests++;assert.equal((await fetch(base+'/missing')).status,404);tests++;console.log('PASS: '+tests+' localhost HTTP tests; no external requests');console.log(JSON.stringify(evaluate(1000,true),null,2));}finally{await new Promise(r=>server.close(r));}}
if(require.main===module){if(process.argv.includes('--test'))selfTest().catch(e=>{console.error(e);process.exitCode=1;});else createServer().listen(8080,'127.0.0.1',()=>console.log('Open http://127.0.0.1:8080'));}
module.exports={evaluate,createServer};

const {chromium}=require('playwright'),http=require('http'),fs=require('fs');
const M={'/f/':'/tmp/x/fig/','/v/':'/tmp/x/wt/build-app/vendor/','/d/':'/tmp/x/wt/build-app/data/'};
const s=http.createServer((q,r)=>{for(const k in M)if(q.url.startsWith(k)){const f=M[k]+q.url.slice(3).split('?')[0];if(fs.existsSync(f)){r.setHeader('content-type',f.endsWith('js')?'text/javascript':f.endsWith('html')?'text/html':'application/octet-stream');return r.end(fs.readFileSync(f))}}r.statusCode=404;r.end()}).listen(0,async()=>{
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage({viewport:{width:1200,height:760},deviceScaleFactor:2});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://localhost:${s.address().port}/f/page.html`);await p.waitForFunction('window.ready',{timeout:20000});
for(const n of process.argv.slice(2)){const d=await p.evaluate(n=>window.draw(n),n);if(n=='f5')console.log(JSON.stringify(d));await p.screenshot({path:`/tmp/x/fig/${n}.png`})}
await b.close();process.exit()});

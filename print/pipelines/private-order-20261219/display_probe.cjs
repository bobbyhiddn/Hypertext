'use strict';
const {chromium}=require('playwright');
const cp=require('node:child_process'),fs=require('node:fs');
const url='https://www.thegamecrafter.com/make/games/9DB4AB6E-E4DA-11F0-8D02-6DECCE0A6439';
const base='/home/cap/.local/share/hypertext-print-chromium';
const exe=cp.execFileSync('bash',['-c','command -v chromium'],{encoding:'utf8'}).trim();
function check(){if(cp.execFileSync('loginctl',['show-session','2','-p','LockedHint','--value'],{encoding:'utf8'}).trim()!=='no') throw Error('not available');}
async function probe(mode){
 check();
 const env={...process.env};
 const headed=mode.startsWith('window');
 const bus=mode.endsWith('desktop');
 if(bus) env.DBUS_SESSION_BUS_ADDRESS='unix:path='+env.XDG_RUNTIME_DIR+'/bus';
 const profile=fs.mkdtempSync(base+'/tmp/render-');
 let context,phase='launch',start=Date.now(),responses=0;
 const say=(...s)=>console.log(mode,phase, Date.now()-start,...s);
 try{
 context=await chromium.launchPersistentContext(profile,{executablePath:exe,env,chromiumSandbox:true,headless:!headed,timeout:14000,ignoreDefaultArgs:['--password-store=basic','--use-mock-keychain'],args:headed?['--ozone-platform=wayland']:[]});
 say('opened'); const p=context.pages()[0]||await context.newPage();
 p.on('response',r=>{if(r.request().isNavigationRequest() && r.url()===url){responses++;say('site',r.status())}});
 p.on('requestfailed',r=>{if(r.url()===url) say((r.failure()?.errorText||'').match(/net::ERR_[A-Z_]+/)?.[0]||'failed')});
 p.on('crash',()=>say('renderer stopped'));
 phase='blank';
 await p.goto('about:blank',{timeout:5500});say('render',await p.evaluate(()=>document.readyState));
 phase='printer';check();
 const r=await p.goto(url,{waitUntil:'domcontentloaded',timeout:14000});
 if(p.url()!==url){say('stopped after redirect');return;}
 const good=p.locator('form').filter({has:p.locator('input#login[name=login]')}).filter({has:p.locator('input#password[type=password]')});
 await good.waitFor({state:'visible',timeout:4000});
 const action=await good.evaluate(e=>e.method.toUpperCase()==='POST'&&e.action==='https://www.thegamecrafter.com/login');
 say('site form',r.status(),action,await good.locator('input#login').isVisible(),await good.locator('input#password').isVisible());
 }catch(e){say(e.name,responses,'responses',e.message.match(/net::ERR_[A-Z_]+|[Tt]imeout \d+ms|[Mm]issing X server|[Ff]ailed to connect to Wayland|[Tt]arget closed|[Pp]age crashed/)?.[0]||'no detail');}
 finally{if(context) await context.close().catch(()=>{});}
}
(async()=>{for(const mode of process.argv.slice(2)){await probe(mode)}})().catch(e=>console.log('stopped',e.name));

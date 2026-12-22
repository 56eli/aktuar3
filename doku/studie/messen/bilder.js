const {chromium,devices}=require('playwright');
(async()=>{const b=await chromium.launch();const [f,o]=process.argv.slice(2);
for(const [n,c] of [['desk',{viewport:{width:1280,height:900},deviceScaleFactor:2}],['phone',devices['iPhone 13']]]){
 const x=await b.newContext({...c,defaultBrowserType:undefined});const p=await x.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+f);
 console.log(n,'overflow',await p.evaluate(b=>document.documentElement.scrollWidth-b,c.viewport.width));
 await p.click('#quote .wahl [data-w=ja]');await p.fill('#quote textarea','auch in special_claims');await p.reload();
 console.log(await p.textContent('#liste'));
 await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:`${o}-${n}-top.png`,fullPage:false});
 for(const id of ['pause','xl','quote','auswahl'])await p.locator('#'+id).screenshot({path:`${o}-${n}-${id}.png`});
 await p.evaluate(()=>document.querySelectorAll('details').forEach(d=>d.open=true));
 await p.locator('#quote').screenshot({path:`${o}-${n}-offen.png`});
}await b.close()})()

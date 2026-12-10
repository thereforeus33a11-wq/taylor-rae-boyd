const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
 const dir=process.argv[2];
 const html='<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1"></head><body>'+fs.readFileSync(path.join(dir,'index.html'),'utf8')+'</body></html>';
 fs.writeFileSync(path.join(dir,'_preview.html'),html);
 const b=await chromium.launch();
 for(const [w,h,n] of [[390,844,'phone'],[1280,900,'desk']]){
  const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1});
  const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto('file://'+path.join(dir,'_preview.html'));await p.waitForTimeout(1500);
  const sw=await p.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.clientWidth,document.body.scrollHeight]);
  console.log(n,'scrollW/clientW/H',sw,'errors',errs.filter(e=>!/fonts\.g/.test(e)));
  await p.screenshot({path:path.join(dir,`_shot_${n}.png`),fullPage:false});
  await p.screenshot({path:path.join(dir,`_shot_${n}_full.png`),fullPage:true});
 }
 await b.close();
})();

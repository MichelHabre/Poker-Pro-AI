import {chromium} from '@playwright/test';
const prefix=process.argv[2]??'v0.3f-review';
const browser=await chromium.launch();const page=await browser.newPage({viewport:{width:1440,height:1120},deviceScaleFactor:1});
await page.emulateMedia({reducedMotion:'reduce'});await page.goto('http://127.0.0.1:4173/Poker-Pro-AI/');await page.waitForFunction(()=>window.pp?.view?.actor==='p0',{},{timeout:120000});
await page.screenshot({path:`docs/screenshots/${prefix}-desktop.png`,fullPage:true});
await page.setViewportSize({width:390,height:844});await page.screenshot({path:`docs/screenshots/${prefix}-mobile.png`,fullPage:true});
console.log(await page.evaluate(()=>({title:document.title,width:document.documentElement.scrollWidth,viewport:innerWidth,view:window.pp.view.stage,boot:window.pp.boot})));
await page.evaluate(()=>window.pp.cancel());await page.setViewportSize({width:1440,height:1120});await page.screenshot({path:`docs/screenshots/${prefix}-unavailable.png`,fullPage:true});
await browser.close();

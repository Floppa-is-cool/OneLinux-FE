// Trusted local host adapter. The supplied HTML, CSS and switcher.js stay intact.
(function(){
 'use strict';
 var $=s=>document.querySelector(s), id=k=>document.getElementById(k);
 var pending;
 window.OneOSHost={current:'one',device:'Galaxy Tab S10 FE',requestSwitch:function(d){
   if(pending||!d||d.from!=='one'||d.to!=='elementary'||d.picture!=='dome')return false;
   return new Promise(function(resolve){
     var expire=setTimeout(function(){window.androidReturn()},12000);
     pending=function(){clearTimeout(expire);resolve(false)};
     if(!AndroidPort.open('elementary'))window.androidReturn();
   });
 }};
 window.androidReturn=function(){
   if(!pending)return;
   var f=pending;pending=null;f();
   setTimeout(function(){id('toast').textContent='One UI is active.'},0)
 };
 window.androidBack=function(){
   if(pending){window.androidReturn();return true}
   if(['settings','askE','askOne','info'].some(k=>id(k).checked)){
     document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}));return true;
   }
   return false;
 };
 // Correct demo statements for the real Android flow. Preserve original structure and art.
 $('.native').textContent='Continue to setup and safety checks. Switching requires a separate confirmation and closes Android apps.';
 $('#question').firstChild.textContent='Prepare ';
 $('label[for="startE"]').textContent='Continue';
 const device=JSON.parse(AndroidPort.tablet());
 $('.tabletLabel small').textContent=device.model+' • '+device.build;
 if(device.model!=='SM-X520')OneOSHost.device=device.model;
 window.androidRate=function(rate){
   id(rate===60?'rate60':'rate90').checked=true;
 };
 document.addEventListener('DOMContentLoaded',()=>androidRate(device.hz));
 $('.details .installed.onOne').textContent='Check setup';
 $('label[for="prefPreview"] small').textContent='Boot animation and pictures • No root';
 $('label[for="prefSession"] small').textContent='Hardware report or OneLinux-FE logs';
 document.querySelectorAll('p,small,span').forEach(function(e){
   if(!e.children.length)e.textContent=e.textContent.replace('OneLinux-FE 0.18','OneLinux-FE 0.20 RADV 1.8').replace('This switcher previews elementary OS and One UI 9 without restarting your device.','Independent Galaxy Tab S10 FE test build. Switching closes Android applications.');
 });
 const row=$('label[for="prefRate"]').cloneNode(true);
 row.htmlFor='feGpu';
 row.tabIndex=0;
 row.setAttribute('role','button');
 row.setAttribute('aria-haspopup','dialog');
 row.querySelector('.glyph').innerHTML='<svg viewBox="0 0 24 24"><path d="M5 5h14v14H5zM9 9h6v6H9zM8 2v3m8-3v3M8 19v3m8-3v3M2 8h3m-3 8h3m14-8h3m-3 8h3"/></svg>';
 row.children[1].innerHTML='Select GPU renderer<small></small>';
 window.feRenderer=function(mode){
   row.querySelector('small').textContent=['llvmpipe • Software','VirGL • Software fallback','RadeonSI • Next start only','RADV 2.0.0 + Zink • Next start only','RADV 1.9.5 + Zink • Next start only'][mode];
 };
 row.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();row.click();}});
 $('label[for="prefRate"]').after(row);
 window.feRenderer(device.renderer);
 const routes={feGpu:'gpu',prefSetup:'setup',prefDevice:'hardware',prefCleanup:'cleanup',prefSession:'logs',prefRate:'rate',prefReturn:'return'};
 document.addEventListener('click',function(e){
   var l=e.target.closest('label.entry');if(!l)return;
   var act=routes[l.htmlFor];if(!act)return;
   e.preventDefault();e.stopImmediatePropagation();AndroidPort.open(act);
 },true);
})();
(function(){
 document.querySelector('.panePreview p').textContent='The elementary animation opens a screenshot gallery. One UI stays active.';
 document.addEventListener('change',function(e){
  if(e.target.id!=='prefDemoE')return;
  setTimeout(function(){
   if(!document.hidden && document.getElementById('settings').checked && document.getElementById('prefDemoE').checked)
      AndroidPort.open('pictures');
  },2900);
 });
})();

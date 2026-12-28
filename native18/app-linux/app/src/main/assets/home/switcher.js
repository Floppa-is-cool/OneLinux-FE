// Optional enhancements. The card, controls and boot animation work without JS.
// Native integration: define window.OneOSHost before loading this file.
// requestSwitch({from, to, picture}) must resolve true on successful handoff.
(function () {
  'use strict';
  var host = window.OneOSHost;
  var native = !!host && typeof host.requestSwitch === 'function';
  var doc = document, root = doc.documentElement;
  var id = function (key) { return doc.getElementById(key); };
  var view = id('viewOne');
  var stage = doc.querySelector('.stage');
  var reduce = id('reduce'), clear = id('clear');
  var modal, previous, origin, timer, busy = false;
  var app = doc.querySelector('.app');
  var demoTimer;
  function endBoot() {
    clearTimeout(demoTimer);
    busy=false;
    app.removeAttribute('inert');
    var target=stage.querySelector(view.checked?'.oneui .more':'.elementary .more');
    if(target) target.focus({preventScroll:true});
  }
  function booting(elementary) {
    if(!native) record('Simulated switch to '+(elementary?'elementary OS':'One UI'));
    busy=true;
    app.setAttribute('inert','');
    var splash=doc.querySelector(elementary?'.bootE':'.bootOne');
    splash.focus({preventScroll:true});
    if(native) { handoff(elementary); return; }
    var duration=parseFloat(getComputedStyle(splash).animationDuration)*1000;
    // Keep focus out of the card until the simulated restart has ended.
    demoTimer=setTimeout(endBoot,duration+50);
  }
  all('.boot',function(el){
    el.addEventListener('animationend',function(event){
      if(event.target===el && !native && busy) endBoot();
    });
  });
  function all(selector, fn) {
    Array.prototype.forEach.call(doc.querySelectorAll(selector), fn);
  }
  if (host && host.device) all('.model', function(el) {el.textContent=host.device;});
  if (host && host.current==='elementary') id('homeE').checked = true;
  if (native) root.classList.add('connected');

  try {
    clear.checked = localStorage.getItem('oneelementary.clear') === 'true';
    reduce.checked = localStorage.getItem('oneelementary.reduce') === 'true';
  } catch (ignore) {}
  // Settings always run locally. Only the main restart action can call the host.
  var prefs=doc.querySelector('.preferences');
  var settingsPage=prefs.querySelector('.settingsPage');
  var lastRow=null, previewTimer=0, events=[];
  function stored(key) {
    try {return localStorage.getItem('oneelementary.'+key);} catch(ignore) {return null;}
  }
  function save(key,value) {
    try {localStorage.setItem('oneelementary.'+key,String(value));} catch(ignore) {}
  }
  function showEvents(){
    var log=id('sessionLog');
    log.textContent='';
    if(!events.length){
      var empty=doc.createElement('li');
      empty.textContent='No activity recorded yet.';
      log.appendChild(empty);
    }
    events.forEach(function(entry){
      var li=doc.createElement('li'), t=doc.createElement('time');
      t.textContent=entry.time;
      li.appendChild(t);
      li.appendChild(doc.createTextNode(entry.message));
      log.appendChild(li);
    });
  }
  function record(message){
    id('cleaned').checked=false;
    events.unshift({time:new Date().toTimeString().slice(0,8),message:message});
    if(events.length>12) events.pop();
    showEvents();
  }
  function currentPref() {
    return prefs.querySelector('.subpage:not([hidden]).shown');
  }
  function refreshPrefs(){
    all('.rateChoice',function(el){
      el.setAttribute('aria-pressed',String(id(el.htmlFor).checked));
    });
    var page=doc.querySelector('input[name="prefPage"]:checked').id;
    var active=id('settings').checked && page!=='prefIndex' ? prefs.querySelector('.pane'+page.slice(4)) : null;
    var old=currentPref();
    if(active===old) return;
    clearTimeout(previewTimer);
    if(old) old.classList.remove('shown');
    if(!active){
      settingsPage.removeAttribute('inert');
      if(lastRow && id('settings').checked) lastRow.focus({preventScroll:true});
      lastRow=null;
      return;
    }
    if(!old) lastRow=settingsPage.querySelector('label[for="'+page+'"]');
    settingsPage.setAttribute('inert','');
    active.classList.add('shown');
    var focus=active.querySelector('label:not(.scrim)');
    if(focus) focus.focus({preventScroll:true});
    if(active.classList.contains('bootPreview')){
      record((page==='prefDemoE'?'elementary OS':'One UI')+' boot preview');
      previewTimer=setTimeout(function(){
        id('prefPreview').checked=true;
        refreshPrefs();
      },3200);
    }
  }
  function settingsChange(target) {
    if(target.id==='settings') {
      id('prefIndex').checked=true;
      if(target.checked) settingsPage.scrollTop=0;
    }
    if(target.name==='refresh'){
      var rate=id('rate90').checked?'90':'60';
      save('rate',rate);
      record('Selected '+rate+' Hz in the demo');
    }
    if(target.id==='removed'){
      save('removed',target.checked);
      record(target.checked?'Removed the demo image':'Installed the demo image');
    }
    if(target.id==='cleaned'){events=[];showEvents();}
    if(target.id==='prefSetup') record(id('removed').checked?'Setup check · Image missing':'Setup check · Ready');
    if(target.name==='prefPage'||target.name==='refresh'||target.id==='settings') refreshPrefs();
  }
  id(stored('rate')==='60'?'rate60':'rate90').checked=true;
  id('removed').checked=!native && !id('homeE').checked && stored('removed')==='true';
  record('Opened the switcher');
  refreshPrefs();

  function update() {
    var next = id('settings').checked ? '.preferences' : id('info').checked ? '.details' :
      (id('askE').checked || id('askOne').checked ? '.confirm' : '');
    if (next && !modal) {
      previous=doc.activeElement;
      modal=doc.querySelector(next);
      doc.querySelector('.app').setAttribute('inert','');
      var target=Array.prototype.find.call(modal.querySelectorAll('label[tabindex]'),function(el){return el.offsetWidth;});
      if(target) target.focus();
    } else if (!next && modal) {
      modal=null;
      doc.querySelector('.app').removeAttribute('inert');
      if(previous && previous.offsetWidth) previous.focus();
    }
    doc.querySelector('.dotE').tabIndex=view.checked?0:-1;
    doc.querySelector('.dotOne').tabIndex=view.checked?-1:0;
    doc.querySelector('.dotE').setAttribute('aria-current',String(!view.checked));
    doc.querySelector('.dotOne').setAttribute('aria-current',String(view.checked));
    doc.querySelector('label[for="clear"]').setAttribute('aria-checked',String(!clear.checked));
    doc.querySelector('label[for="reduce"]').setAttribute('aria-checked',String(reduce.checked));
  }
  function finish(ok, elementary) {
    record(ok?'Host switched to '+(elementary?'elementary OS':'One UI'):'Host switch failed');
    var activeElementary=ok?elementary:!elementary;
    id(activeElementary?'homeE':'homeOne').checked=true;
    root.classList.remove('pending');
    endBoot();
    if(!ok) {
      id('toast').textContent='Could not switch systems. Please try again.';
      clearTimeout(timer);
      timer=setTimeout(function(){id('toast').textContent='';},3500);
    }
    update();
  }
  function handoff(elementary) {
    var target = elementary ? 'elementary' : 'one';
    var data = {from:elementary?'one':'elementary',to:target,picture:elementary?'dome':'bloom'};
    root.classList.add('pending');
    Promise.resolve().then(function(){return host.requestSwitch(data);})
      .then(function(ok){finish(ok===true,elementary);},function(){finish(false,elementary);});
  }
  all('label:not(.scrim)', function(el){
    el.tabIndex=0;
    if(el.classList.contains('entry')) el.setAttribute('aria-haspopup','dialog');
    if (!el.hasAttribute('role')) el.setAttribute('role','button');
  });
  doc.addEventListener('change',function(e) {
    if (e.target===clear || e.target===reduce) {
      try {localStorage.setItem('oneelementary.'+e.target.id,String(e.target.checked));} catch(ignore) {}
    }
    settingsChange(e.target);
    update();
    if (e.target===id('startE') || e.target===id('startOne')) booting(e.target===id('startE'));
  });
  // Move the hidden card to the requested edge before a button or key turn.
  function prepareSide(direction) {
    if (busy || modal || origin || stage.classList.contains('dragging')) return;
    var exitE = view.checked ? direction : -direction;
    stage.classList.add('prepare');
    stage.style.setProperty('--exit-e',exitE*100+'%');
    stage.style.setProperty('--exit-one',-exitE*100+'%');
    stage.getBoundingClientRect();
    stage.classList.remove('prepare');
  }
  all('label[for="viewOne"]',function(button){
    button.addEventListener('click',function(e) {
      if(busy || modal || button.getAttribute('aria-current')==='true') {
        e.preventDefault();
        return;
      }
      prepareSide(button.id==='prev' || button.classList.contains('dotE') ? -1 : 1);
    });
  });
  function toggle() {
    if (!busy && !modal) {view.checked=!view.checked;update();}
  }
  doc.addEventListener('keydown',function(e){
    if (busy) {if(!e.metaKey && !e.ctrlKey && !e.altKey) e.preventDefault();return;}
    if (e.key==='Escape' && modal) {
      if(modal===prefs) {
        e.preventDefault();
        var opened=currentPref();
        if(opened) opened.querySelector('label').click();
        else prefs.querySelector('.goBack').click();
        return;
      }
      var ctl=modal.querySelector('.scrim');
      if(id('askOne').checked) ctl=modal.querySelector('.scrim.onE');
      ctl.click();return;
    }
    if (modal && e.key==='Tab') {
      var controls=Array.prototype.filter.call((currentPref()||modal).querySelectorAll('label[tabindex]'), function(el){return el.offsetWidth;});
      var pos=controls.indexOf(doc.activeElement);
      controls[(pos+(e.shiftKey?-1:1)+controls.length)%controls.length].focus();
      e.preventDefault();return;
    }
    if (e.altKey||e.ctrlKey||e.metaKey||e.repeat) return;
    if(!modal && (e.key==='ArrowRight'||e.key==='ArrowLeft')) {
      e.preventDefault();
      prepareSide(e.key==='ArrowRight'?1:-1);
      toggle();
    }
    if((e.key===' '||e.key==='Enter') && e.target.tagName==='LABEL') {e.preventDefault();e.target.click();}
  });
  // Follow the finger as the wallpaper moves. On release the CSS transition
  // finishes the slide or springs back to the original page.
  var one=stage.querySelector('.oneui');
  var elementary=stage.querySelector('.elementary');
  var motionQuery=window.matchMedia('(prefers-reduced-motion:reduce)');
  function resetDrag() {
    stage.classList.remove('dragging');
    [one,elementary].forEach(function(el) {
      el.style.removeProperty('transform');
      el.style.removeProperty('visibility');
    });
    origin=null;
  }
  stage.addEventListener('pointerdown',function(e){
    if(!e.isPrimary || e.button!==0 || busy || modal) return;
    origin={id:e.pointerId,x:e.clientX,y:e.clientY,width:stage.clientWidth};
  });
  document.addEventListener('pointermove',function(e){
    if(!origin || origin.id!==e.pointerId) return;
    var dx=e.clientX-origin.x,dy=e.clientY-origin.y;
    if(!origin.moving && Math.abs(dx)<Math.max(8,Math.abs(dy)*1.3)) return;
    origin.moving=true;
    if(reduce.checked || motionQuery.matches) return;
    var ratio=Math.min(1,Math.max(-1,dx/origin.width));
    var incoming=view.checked?elementary:one;
    var leaving=view.checked?one:elementary;
    stage.classList.add('dragging');
    leaving.style.transform='translate3d('+ratio*100+'%,0,0)';
    incoming.style.transform='translate3d('+(ratio+(ratio<=0?1:-1))*100+'%,0,0)';
  });
  doc.addEventListener('pointercancel',resetDrag);
  window.addEventListener('blur',resetDrag);
  doc.addEventListener('pointerup',function(e){
    if(!origin || origin.id!==e.pointerId) return;
    var dx=e.clientX-origin.x,dy=e.clientY-origin.y;
    var moved=origin.moving;
    var change=Math.abs(dx)>Math.max(Math.min(68,origin.width*.135),Math.abs(dy)*1.4);
    if(moved && stage.classList.contains('dragging')) {
      // Keep the outgoing edge on the side the gesture chose.
      var dir=dx<0?-1:1;
      var exit=change?dir:-dir;
      var side=view.checked!==change ? exit : -exit;
      stage.style.setProperty('--exit-e',side*100+'%');
      stage.style.setProperty('--exit-one',-side*100+'%');
      stage.getBoundingClientRect();
    }
    resetDrag();
    if(change) toggle();
    if(moved || change) {
      var suppress=function(evt){evt.stopImmediatePropagation();evt.preventDefault();};
      doc.addEventListener('click',suppress,true);
      setTimeout(function(){doc.removeEventListener('click',suppress,true);},120);
    }
  });
  // Dismiss a phone sheet with a downward swipe from its top edge.
  all('.grip',function(grip){
    var panel=grip.parentElement, start=null;
    function snapBack() {
      start=null;
      panel.style.transition='transform .2s ease-out';
      panel.style.removeProperty('transform');
    }
    grip.addEventListener('pointerdown',function(e) {
      if(!e.isPrimary || e.button!==0) return;
      start=e.clientY;
      grip.setPointerCapture(e.pointerId);
      panel.style.transition='none';
    });
    grip.addEventListener('pointermove',function(e) {
      if(start===null || reduce.checked || motionQuery.matches) return;
      panel.style.transform='translateY('+Math.max(0,e.clientY-start)+'px)';
    });
    grip.addEventListener('pointercancel',snapBack);
    grip.addEventListener('pointerup',function(e) {
      if(start===null) return;
      var dismiss=modal && e.clientY-start>52;
      snapBack();
      if(dismiss) modal.querySelector(id('askOne').checked?'.scrim.onE':'.scrim').click();
    });
  });
  doc.addEventListener('click',function(e){
    if(!id('settings').checked) return;
    var label=e.target.closest('label[for="removed"]');
    if(!label) return;
    // Move focus when an install or remove button is replaced by its result.
    setTimeout(function(){
      var pane=currentPref();
      if(pane) pane.querySelector('label.round').focus({preventScroll:true});
    },0);
  });
  var photo=doc.querySelector('.photo');
  function fallback(){photo.hidden=true;}
  photo.addEventListener('error',fallback);
  if(photo.complete&&!photo.naturalWidth) fallback();
  update();
})();

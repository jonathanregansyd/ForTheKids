// All game layers use one measured visible viewport, including Safari zoom/pan.
export function visibleFrame(layoutWidth,layoutHeight,visual){
 const valid=n=>Number.isFinite(n)&&n>0;
 const width=valid(visual?.width)?visual.width:layoutWidth;
 const height=valid(visual?.height)?visual.height:layoutHeight;
 return {width:Math.max(1,width),height:Math.max(1,height),left:Math.max(0,visual?.offsetLeft||0),top:Math.max(0,visual?.offsetTop||0)};
}
export function installViewport(app,onChange=()=>{}){
 let queued=false,previous='';
 const sync=()=>{queued=false;const v=visibleFrame(window.innerWidth,window.innerHeight,window.visualViewport);const key=[v.width,v.height,v.left,v.top].join(',');if(key===previous)return;previous=key;
 Object.assign(app.style,{width:v.width+'px',height:v.height+'px',left:v.left+'px',top:v.top+'px'});
 app.dataset.compact=v.height<520?'true':'false';app.dataset.portrait=v.height>v.width?'true':'false';
 const unit=Math.min(1,Math.max(.68,Math.min(v.width/700,v.height/600)));
 app.style.setProperty('--control-scale',unit);app.style.setProperty('--edge',Math.max(10,Math.min(25,v.width*.025))+'px');
 onChange(v);};
 const queue=()=>{if(!queued){queued=true;requestAnimationFrame(sync);}};
 for(const event of ['resize','orientationchange','pageshow'])window.addEventListener(event,queue);
 window.visualViewport?.addEventListener('resize',queue);window.visualViewport?.addEventListener('scroll',queue);
 document.addEventListener('visibilitychange',queue);
 for(const event of ['gesturestart','gesturechange','gestureend'])document.addEventListener(event,e=>e.preventDefault(),{passive:false});
 document.addEventListener('touchmove',e=>{if(!e.target.closest('.modal-card'))e.preventDefault();},{passive:false});
 sync();return sync;
}

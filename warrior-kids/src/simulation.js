export const MAPS = {
 earth:{name:'Earth Patrol',subtitle:'Our blue home',color:0x238cca,atmosphere:0x55caff,fact:'Earth has oceans of liquid water and a blanket of air.',seed:17},
 mars:{name:'Mars Adventure',subtitle:'The red planet',color:0xc85e36,atmosphere:0xf79a65,fact:'Rusty minerals give Mars its reddish colour.',seed:41},
 saturn:{name:'Saturn Ring Run',subtitle:'Race among the rings',color:0xd5ba7a,atmosphere:0xffdba1,fact:'Saturn’s rings are made mostly of pieces of ice.',seed:83}
};
import {getTrack,sampleTrack,trackPosition,circularDistance,raceLayout,RACE_LAPS} from './tracks.js';
import {RACE_ITEMS,ADVENTURE_ITEMS} from './powerups.js';
export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
export const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y,a.z-b.z);
export function direction(p){const c=Math.cos(p.pitch);return {x:-Math.sin(p.yaw)*c,y:Math.sin(p.pitch),z:-Math.cos(p.yaw)*c};}
export function safeInput(v={}){v=v&&typeof v==='object'?v:{};const n=k=>Number.isFinite(v[k])?v[k]:0;return {x:clamp(n('x'),-1,1),y:clamp(n('y'),-1,1),fire:v.fire===true,boost:v.boost===true,boostSeq:Number.isSafeInteger(v.boostSeq)?clamp(v.boostSeq,0,2147483647):0,brake:v.brake===true,drift:v.drift===true,useItem:v.useItem===true};}
function random(seed){return ()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};}
function effects(){return {shield:0,rocket:0,rainbow:0,triple:0,magnet:0,turbo:0,slow:0};}
export function racePose(p){const t=trackPosition(getTrack(p.trackId),p.raceS,p.lane,4+p.airHeight);Object.assign(p,{x:t.x,y:t.y,z:t.z,yaw:t.frame.yaw,pitch:t.frame.pitch,bank:t.frame.bank});}
export function movePlayer(p,input,dt,mode){
 if(p.finished)return;const i=safeInput(input);p.effects??=effects();
 // A charge is spent once. The burst survives release; held/repeated packets cannot restart it.
 const pressed=(i.boost&&!p.boostDown)||i.boostSeq>(p.boostSeq||0);
 p.boostDown=i.boost;p.boostSeq=Math.max(p.boostSeq||0,i.boostSeq);
 p.boostTime=Math.max(0,(p.boostTime||0)-dt);
 if(pressed&&p.energy>=100&&p.boostTime===0&&!i.brake){p.energy=0;p.boostTime=mode==='race'?100/30:100/27;}
 p.boostActive=p.boostTime>0;
 if(!p.boostActive)p.energy=clamp(p.energy+(mode==='race'?20:18)*dt,0,100);

 if(mode==='race'){
  const track=getTrack(p.trackId);const drifting=i.drift&&Math.abs(i.x)>.16&&p.speed>45&&!i.brake;
  if(drifting){p.driftCharge=clamp(p.driftCharge+dt*.65,0,2);p.drifting=true;}else if(p.drifting){if(p.driftCharge>.55){p.effects.turbo=Math.max(p.effects.turbo,1+p.driftCharge);p.driftReleased=true;}p.driftCharge=0;p.drifting=false;}
  const boosted=p.boostActive||p.effects.turbo>0;p.boosting=boosted;const desired=i.brake?8:p.effects.rocket>0?205:p.effects.rainbow>0?175:boosted?152:106;
  const onRail=Math.abs(p.lane)>=track.width/2-4&&Math.sign(i.x)===Math.sign(p.lane)&&Math.abs(i.x)>.05;const speedTarget=desired*(p.effects.slow>0?.55:1)*(i.brake?1:1+(p.ai?0:p.catchup||0))*(onRail?.85:1);p.speed+=(speedTarget-p.speed)*Math.min(1,dt*2.5);
  const steering=i.x*p.speed*(drifting?.42:.32);p.lateralSpeed+=(steering-p.lateralSpeed)*Math.min(1,dt*(drifting?2.4:6));p.lane+=p.lateralSpeed*dt;
  p.driftTilt+=(i.x*(drifting?.68:.13)-p.driftTilt)*Math.min(1,dt*5);
  const limit=track.width/2-4;if(Math.abs(p.lane)>limit){p.lane=clamp(p.lane,-limit,limit);if(Math.sign(p.lateralSpeed)===Math.sign(p.lane))p.lateralSpeed=0;if(p.railCooldown<=0){p.railCooldown=.65;p.railHit=true;}}
  p.raceS+=p.speed*dt*(1-Math.min(.1,Math.abs(p.lateralSpeed)*.001));
  if(p.airHeight>0||p.verticalSpeed>0){p.verticalSpeed-=45*dt;p.airHeight=Math.max(0,p.airHeight+p.verticalSpeed*dt);if(!p.airHeight)p.verticalSpeed=0;}
  racePose(p);return;
 }
 p.yaw-=i.x*1.5*dt;p.pitch=clamp(p.pitch+i.y*1.1*dt,-1.4,1.4);
 p.boosting=p.boostActive;const desired=i.brake?0:p.effects.rocket>0?95:p.boostActive?66:29;p.speed+=(desired-p.speed)*Math.min(1,dt*4);
 const d=direction(p);p.x+=d.x*p.speed*dt;p.y+=d.y*p.speed*dt;p.z+=d.z*p.speed*dt;
}
export class World{
 constructor({map='earth',mode='adventure',seed=42,countdown=3}={}){this.map=MAPS[map]?map:'earth';this.mode=mode==='race'?'race':'adventure';this.time=0;this.countdown=countdown;this.players={};this.rocks=[];this.enemies=[];this.bullets=[];this.pickups=[];this.hazards=[];this.boostPads=[];this.events=[];this.seq=0;this.nextId=1;this.random=random(seed+MAPS[this.map].seed);this.progress={rocks:0,enemies:0,complete:false};this.waveTimer=7;this.spawnWorld();}
 event(type,data={}){this.events.push({id:++this.seq,...data,type});if(this.events.length>60)this.events.shift();}
 spawnWorld(){
  if(this.mode==='race'){const track=getTrack(this.map),layout=raceLayout(track);for(const s of layout.podRows)for(const lane of [-13,0,13]){const pos=trackPosition(track,s,lane,6);this.pickups.push({id:'c'+this.nextId++,x:pos.x,y:pos.y,z:pos.z,s,lane,type:'mystery',availableAt:0});}for(const [i,pad] of layout.pads.entries()){const pos=trackPosition(track,pad.s,pad.lane,.25);this.boostPads.push({id:'pad'+i,...pad,width:17,...pos});}return;}
  for(let i=0;i<55;i++)this.spawnRock();for(let i=0;i<5;i++)this.spawnEnemy(i);for(let i=0;i<24;i++){const a=i/24*Math.PI*2;this.pickups.push({id:'c'+this.nextId++,x:Math.sin(a)*210,y:20+Math.sin(a*3)*25,z:Math.cos(a)*210,type:ADVENTURE_ITEMS[i%ADVENTURE_ITEMS.length],availableAt:0});}
 }
 spawnRock(){const a=this.random()*Math.PI*2,r=125+this.random()*270;this.rocks.push({id:'r'+this.nextId++,x:Math.sin(a)*r,y:(this.random()-.5)*135,z:Math.cos(a)*r,r:3+this.random()*5,shape:Math.floor(this.random()*1000),hp:2});}
 spawnEnemy(index=0){const a=index/5*Math.PI*2+this.time*.07;this.enemies.push({id:'e'+this.nextId++,x:Math.sin(a)*185,y:20+index*7,z:Math.cos(a)*185,hp:3,cooldown:1.5+index*.25,phase:a,yaw:0,warning:false});}
 addPlayer(id,color='cyan',ai=false){const index=Object.keys(this.players).length;const p={id,color:['cyan','pink','lime'].includes(color)?color:'cyan',x:index*20-10,y:20,z:245,yaw:0,pitch:0,bank:0,speed:0,hp:100,energy:100,score:0,invincible:3,shot:0,lap:0,finished:false,finishTime:0,ai,trackId:this.map,raceS:0,lane:(index-1)*10,lateralSpeed:0,airHeight:0,verticalSpeed:0,driftTilt:0,driftCharge:0,drifting:false,railCooldown:0,effects:effects(),item:null,useDown:false,lastPad:'',lastHit:-10,catchup:0,catchupActive:false,boosting:false,boostActive:false,boostTime:0,boostDown:false,boostSeq:0,aiBoost:false};if(this.mode==='race')racePose(p);this.players[id]=p;return p;}
 removePlayer(id){delete this.players[id];}
 damage(p,amount){if(p.invincible>0||p.finished||p.effects.shield>0||p.effects.rainbow>0)return;p.hp-=amount;p.lastHit=this.time;p.invincible=.6;this.event('hit',{player:p.id});if(p.hp<=0){p.hp=100;p.invincible=4;p.speed=0;p.x=0;p.y=45;p.z=270;p.yaw=0;p.pitch=0;this.event('respawn',{player:p.id});}}
 destroy(e,player){if(e.destroyed)return;e.destroyed=true;e.hp=0;const p=this.players[player];if(p)p.score+=e.r?10:50;this.progress[e.r?'rocks':'enemies']++;this.event('explode',{x:e.x,y:e.y,z:e.z,kind:e.r?'rock':'enemy',player});}
 fire(p){let d=direction(p),best=.94,target=null;for(const e of [...this.enemies,...this.rocks]){if(e.hp<=0)continue;const dist=distance(p,e);if(dist>190||dist<1)continue;const dot=((e.x-p.x)*d.x+(e.y-p.y)*d.y+(e.z-p.z)*d.z)/dist;if(dot>best){best=dot;target=e;}}if(target){const dist=distance(p,target);d={x:(target.x-p.x)/dist,y:(target.y-p.y)/dist,z:(target.z-p.z)/dist};}for(const spread of p.effects.triple>0?[-.085,0,.085]:[0]){const dx=d.x*Math.cos(spread)-d.z*Math.sin(spread),dz=d.x*Math.sin(spread)+d.z*Math.cos(spread);this.bullets.push({id:'b'+this.nextId++,owner:p.id,x:p.x+dx*7,y:p.y+d.y*7,z:p.z+dz*7,vx:dx*210,vy:d.y*210,vz:dz*210,ttl:1.7,enemy:false,powered:p.effects.triple>0});}this.event('shot',{player:p.id});}
 activate(p,type){
  if(type==='rocket')p.effects.rocket=this.mode==='race'?3.5:7;
  if(type==='shield'){p.effects.shield=10;p.hp=Math.min(100,p.hp+35);}
  if(type==='rainbow')p.effects.rainbow=6;
  if(type==='triple')p.effects.triple=15;
  if(type==='magnet')p.effects.magnet=15;
  if(type==='star'){p.score+=25;p.energy=100;}
  if(type==='pulse'){const track=getTrack(this.map);for(const other of Object.values(this.players)){const gap=circularDistance(p.raceS,other.raceS,track.length);if(other.id!==p.id&&gap>0&&gap<280&&other.effects.shield<=0&&other.effects.rainbow<=0)other.effects.slow=3;}this.event('pulse',{x:p.x,y:p.y,z:p.z,player:p.id});}
  if(type==='jelly'){const pos=trackPosition(getTrack(this.map),p.raceS-12,p.lane,2);this.hazards.push({id:'j'+this.nextId++,owner:p.id,s:p.raceS-12,lane:p.lane,x:pos.x,y:pos.y,z:pos.z,ttl:14});}
  if(type==='nova'){for(const e of [...this.rocks,...this.enemies])if(distance(p,e)<160)this.destroy(e,p.id);this.event('nova',{x:p.x,y:p.y,z:p.z,player:p.id});}
  this.event('power',{player:p.id,power:type});
 }
 collect(p,c){c.availableAt=this.time+(this.mode==='race'?7:14);if(c.type==='mystery'){if(!p.item)p.item=RACE_ITEMS[Math.floor(this.random()*RACE_ITEMS.length)];else{p.energy=100;this.event('pickup',{player:p.id,pickupKind:'boost-refill'});return;}this.event('pickup',{player:p.id,pickupKind:p.item||'rocket'});}else if(c.type==='nova'){p.item='nova';this.event('pickup',{player:p.id,pickupKind:'nova'});}else{this.activate(p,c.type);this.event('pickup',{player:p.id,pickupKind:c.type});}}
 tick(dt,inputs={}){
  dt=clamp(dt,0,.05);if(!Number.isFinite(dt))return;
  if(this.mode==='race'&&this.countdown>0){this.countdown=Math.max(0,this.countdown-dt);return;}this.time+=dt;
  const bots=Object.values(this.players).filter(p=>p.ai),botLead=bots.length?Math.max(...bots.map(p=>p.raceS)):null;
  for(const p of Object.values(this.players)){
   if(this.mode==='race'&&!p.ai){const gap=botLead===null?-Infinity:botLead-p.raceS;if(gap>25)p.catchupActive=true;if(gap< -60)p.catchupActive=false;const assist=p.catchupActive?(.18*clamp((gap+60)/60,0,1)+.14*clamp(gap/240,0,1)):0;p.catchup+=(assist-p.catchup)*(1-Math.exp(-dt*2));}
   let input=safeInput(inputs[p.id]);if(p.ai){p.aiBoost=p.energy>=100&&!p.boostActive;const laneGoal=Math.sin(this.time*.45+(p.color==='pink'?0:2))*11;input={x:clamp((laneGoal-p.lane)*.1,-.7,.7),boost:p.aiBoost,drift:Math.sin(this.time*.8)>0.3,useItem:!!p.item};}
   for(const k of Object.keys(p.effects))p.effects[k]=Math.max(0,p.effects[k]-dt);p.invincible=Math.max(0,p.invincible-dt);p.railCooldown=Math.max(0,p.railCooldown-dt);p.shot-=dt;if(this.time-p.lastHit>4)p.hp=Math.min(100,p.hp+dt*2);
   if(input.useItem&&!p.useDown&&p.item){const type=p.item;p.item=null;this.activate(p,type);}p.useDown=!!input.useItem;
   movePlayer(p,input,dt,this.mode);
   if(this.mode==='race'){
    const track=getTrack(this.map);if(p.driftReleased){p.driftReleased=false;this.event('driftboost',{player:p.id});}if(p.railHit){p.railHit=false;this.event('rail',{player:p.id,x:p.x,y:p.y,z:p.z});}
    const lap=Math.floor(p.raceS/track.length);if(lap>p.lap&&!p.finished){p.lap=lap;if(lap>=RACE_LAPS){p.finished=true;p.finishTime=this.time;this.event('finish',{player:p.id,time:this.time});}else this.event('lap',{player:p.id});}
    for(const pad of this.boostPads){const token=pad.id+':'+p.lap;if(Math.abs(circularDistance(p.raceS,pad.s,track.length))<8&&Math.abs(p.lane-pad.lane)<pad.width/2&&p.lastPad!==token){p.lastPad=token;p.effects.turbo=Math.max(2,p.effects.turbo);if(pad.jump&&p.airHeight===0)p.verticalSpeed=27;this.event('pad',{player:p.id,jump:pad.jump});}}
    for(const h of this.hazards)if(h.owner!==p.id&&h.ttl>0&&Math.abs(circularDistance(p.raceS,h.s,track.length))<10&&Math.abs(p.lane-h.lane)<9){if(p.effects.shield<=0&&p.effects.rainbow<=0){p.effects.slow=2.5;this.event('jellyhit',{player:p.id});}h.ttl=0;}
   }else{
    if(input.fire&&p.shot<=0){this.fire(p);p.shot=p.effects.triple>0?.18:.23;}
    const radius=Math.hypot(p.x,p.y,p.z);if(radius<96){const scale=98/Math.max(radius,1);p.x*=scale;p.y*=scale;p.z*=scale;p.yaw+=Math.PI;p.speed=8;this.damage(p,10);}if(radius>650){p.yaw=Math.atan2(p.x,p.z);p.pitch=-Math.atan2(p.y,Math.hypot(p.x,p.z));this.event('boundary',{player:p.id});}
    for(const r of this.rocks)if(r.hp>0&&distance(p,r)<r.r+3)this.damage(p,10);
   }
   for(const c of this.pickups){if(c.availableAt>this.time||p.finished)continue;let dist=distance(p,c);if(this.mode==='adventure'&&p.effects.magnet>0&&dist<100&&dist>1){const pull=Math.min(1,dt*2.8);c.x+=(p.x-c.x)*pull;c.y+=(p.y-c.y)*pull;c.z+=(p.z-c.z)*pull;dist=distance(p,c);}if(dist<(this.mode==='race'?10:13))this.collect(p,c);}
  }
  for(const h of this.hazards)h.ttl-=dt;this.hazards=this.hazards.filter(h=>h.ttl>0);
  if(this.mode==='race')return;
  for(const e of this.enemies){
   if(e.hp<=0)continue;e.phase+=dt*.65;e.cooldown-=dt;const p=Object.values(this.players).sort((a,b)=>distance(e,a)-distance(e,b))[0];if(!p)continue;
   const dist=Math.max(1,distance(e,p)),dx=(p.x-e.x)/dist,dy=(p.y-e.y)/dist,dz=(p.z-e.z)/dist;
   const chase=dist>95?34:dist<55?-15:0,strafe=dist<150?18:5;e.x+=(dx*chase-dz*strafe)*dt;e.y+=(dy*chase+Math.sin(e.phase)*4)*dt;e.z+=(dz*chase+dx*strafe)*dt;
   const radius=Math.hypot(e.x,e.y,e.z);if(radius<112){const scale=112/Math.max(1,radius);e.x*=scale;e.y*=scale;e.z*=scale;e.x+=-e.z/radius*dt*24;e.z+=e.x/radius*dt*24;}
   e.yaw=Math.atan2(-dx,-dz);e.warning=dist<240&&e.cooldown<.5;
   if(dist<240&&e.cooldown<=0){const aim=direction(p),lead=dist/90*.35,target={x:p.x+aim.x*p.speed*lead,y:p.y+aim.y*p.speed*lead,z:p.z+aim.z*p.speed*lead},d=Math.max(1,distance(e,target));this.bullets.push({id:'b'+this.nextId++,owner:e.id,x:e.x,y:e.y,z:e.z,vx:(target.x-e.x)/d*82,vy:(target.y-e.y)/d*82,vz:(target.z-e.z)/d*82,ttl:3.2,enemy:true});e.cooldown=1.6+(this.random()*.55);this.event('enemyshot',{enemy:e.id});}
  }
  for(const b of this.bullets){b.x+=b.vx*dt;b.y+=b.vy*dt;b.z+=b.vz*dt;b.ttl-=dt;if(Math.hypot(b.x,b.y,b.z)<80){b.ttl=0;continue;}if(b.enemy){for(const p of Object.values(this.players))if(distance(b,p)<6){this.damage(p,8);b.ttl=0;break;}}else{for(const e of [...this.rocks,...this.enemies])if(e.hp>0&&distance(b,e)<(e.r||5)+2){e.hp--;b.ttl=0;if(e.hp<=0)this.destroy(e,b.owner);break;}}}
  this.bullets=this.bullets.filter(b=>b.ttl>0);this.rocks=this.rocks.filter(r=>r.hp>0);this.enemies=this.enemies.filter(e=>e.hp>0);
  this.waveTimer-=dt;if(this.waveTimer<0){this.waveTimer=7;if(this.enemies.length<5)this.spawnEnemy(Math.floor(this.random()*5));if(this.rocks.length<35)for(let i=0;i<5;i++)this.spawnRock();}
  if(this.progress.rocks>=8&&this.progress.enemies>=3&&!this.progress.complete){this.progress.complete=true;this.event('mission');}
 }
 snapshot(){return {map:this.map,mode:this.mode,time:this.time,countdown:Number.isFinite(this.countdown)?Math.max(0,this.countdown):-1,players:this.players,rocks:this.rocks,enemies:this.enemies,bullets:this.bullets,pickups:this.pickups,hazards:this.hazards,boostPads:this.boostPads,events:this.events,progress:this.progress};}
}

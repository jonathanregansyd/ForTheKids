export const TRACKS={
 earth:{name:'Cloudline Circuit',tag:'Rolling hills · wide corners',width:46,color:0x5ee5ec,points:[[0,20,310],[240,75,270],[360,125,40],[250,60,-250],[0,-15,-360],[-250,-35,-250],[-360,40,20],[-230,110,270]]},
 mars:{name:'Canyon Comet',tag:'Chicanes · jumps · sharp turns',width:42,color:0xffa86d,points:[[0,20,330],[240,30,290],[370,75,120],[210,135,-10],[350,90,-220],[120,15,-370],[-140,-25,-340],[-190,50,-150],[-360,110,-50],[-330,20,220],[-140,-30,290]]},
 saturn:{name:'Ring Rapids',tag:'Big swoops · banked bends',width:48,color:0xc4a3ff,points:[[0,40,360],[230,150,310],[370,190,50],[250,50,-270],[0,-65,-390],[-240,15,-270],[-380,170,-20],[-250,220,240],[-90,135,300]]}
};

export const RACE_LAPS=3;
const cache=new Map();
const length=v=>Math.hypot(v.x,v.y,v.z);
const normalize=v=>{const l=length(v)||1;return {x:v.x/l,y:v.y/l,z:v.z/l};};
const delta=(a,b)=>({x:b.x-a.x,y:b.y-a.y,z:b.z-a.z});
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function catmull(p0,p1,p2,p3,t){return .5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t);}
function derivative(p0,p1,p2,p3,t){return .5*((-p0+p2)+2*(2*p0-5*p1+4*p2-p3)*t+3*(-p0+3*p1-3*p2+p3)*t*t);}
function curve(points,u,derivativeOnly=false){const n=points.length,wrapped=((u%n)+n)%n,k=Math.floor(wrapped),t=wrapped-k,fn=derivativeOnly?derivative:catmull;const p=[0,1,2].map(axis=>fn(points[(k+n-1)%n][axis],points[k][axis],points[(k+1)%n][axis],points[(k+2)%n][axis],t));return {x:p[0],y:p[1],z:p[2]};}
export function getTrack(map='earth'){
 if(cache.has(map))return cache.get(map);const def=TRACKS[map]||TRACKS.earth,n=def.points.length,count=768;let total=0;const samples=[];
 for(let i=0;i<=count;i++){const point={...curve(def.points,i/count*n),s:0,u:i/count*n};if(i)total+=length(delta(samples[i-1],point));point.s=total;samples.push(point);}
 // About 45 seconds at cruising speed, or 38–42 seconds with occasional boosts.
 const scale=4800/total,points=def.points.map(p=>p.map(v=>v*scale));for(const p of samples){p.x*=scale;p.y*=scale;p.z*=scale;p.s*=scale;}
 const track={...def,points,id:map,samples,length:4800,count};cache.set(map,track);return track;
}
export function sampleTrack(track,distance){
 const s=((distance%track.length)+track.length)%track.length,points=track.samples;let low=0,high=points.length-1;while(high-low>1){const mid=(low+high)>>1;if(points[mid].s<=s)low=mid;else high=mid;}
 const a=points[low],b=points[high],fraction=(s-a.s)/(b.s-a.s||1),u=a.u+(b.u-a.u)*fraction,point=curve(track.points,u);
 const tangent=normalize(curve(track.points,u,true)),yaw=Math.atan2(-tangent.x,-tangent.z),pitch=Math.asin(clamp(tangent.y,-1,1));
 const ta=normalize(curve(track.points,u-.035,true)),tb=normalize(curve(track.points,u+.035,true)),ya=Math.atan2(-ta.x,-ta.z),yb=Math.atan2(-tb.x,-tb.z),turn=Math.atan2(Math.sin(yb-ya),Math.cos(yb-ya)),bank=clamp(-turn*1.2,-.3,.3);
 const rightFlat=normalize({x:-tangent.z,y:0,z:tangent.x}),upFlat={x:-rightFlat.z*tangent.y,y:rightFlat.z*tangent.x-rightFlat.x*tangent.z,z:rightFlat.x*tangent.y};
 const right={x:rightFlat.x*Math.cos(bank)+upFlat.x*Math.sin(bank),y:upFlat.y*Math.sin(bank),z:rightFlat.z*Math.cos(bank)+upFlat.z*Math.sin(bank)};
 const up={x:right.y*tangent.z-right.z*tangent.y,y:right.z*tangent.x-right.x*tangent.z,z:right.x*tangent.y-right.y*tangent.x};
 return {...point,tangent,right,up,yaw,pitch,bank,turn};
}
export function trackPosition(track,s,lane=0,height=4){const t=sampleTrack(track,s);return {x:t.x+t.right.x*lane+t.up.x*height,y:t.y+t.right.y*lane+t.up.y*height,z:t.z+t.right.z*lane+t.up.z*height,frame:t};}
export function raceLayout(track){return {podRows:[.18,.68].map(f=>f*track.length),pads:[{s:track.length*.4,lane:10,jump:false},{s:track.length*.85,lane:-10,jump:true}]};}
export function circularDistance(a,b,length){let d=(b-a)%length;if(d>length/2)d-=length;if(d<-length/2)d+=length;return d;}

'use strict';
const controls={
 head:[['look','Look up','抬頭',-23,62],['yawHead','Turn','轉頭',-65,65],['rollHead','Tilt','側傾',-24,24],['neck','Neck','頸部',-26,37]],
 jaw:[['jaw','Open jaw','張口',0,42]],
 torso:[['twist','Twist','轉身',-38,38],['lean','Lean','前傾',-16,25],['tilt','Side tilt','側傾',-18,18],['hatch','Plasma hatch','電漿艙門',0,100]],
 tail:[['tailLift','Lift','抬尾',-9,58],['tailSwing','Sweep','擺尾',-82,82],['tip','Tip curl','尾端彎曲',-65,65]],
 arm:[['arm','Raise','前舉',-61,122],['spread','Lift outward','側舉',-5,88],['swing','Swing','擺動',-45,45]],
 bend:[['bend','Bend','彎曲',-36,74],['roll','Rotate','旋轉',-55,55]],
 wrist:[['wrist','Flex','屈伸',-56,63],['turn','Turn','旋轉',-55,55],['grip','Clench','握拳',0,100]],
 hip:[['hip','Raise','前抬',-25,60],['wide','Spread','側抬',-6,37],['yaw','Turn','旋轉',-21,34]],
 knee:[['knee','Bend','彎曲',0,92]],
 foot:[['ankle','Ankle','腳踝',-44,60],['foot','Turn','旋轉',-24,34],['toe','Toe','腳尖',-32,34]]
};
const single=['torso','jaw','head','tail'];
const effects=['mega','laser','plasma','charge','anchor','shock','heat'];
const neutral={framed:0,flight:0,bank:0,lift:0,phase:0,...Object.fromEntries(effects.map(k=>[k,0]))};
for(const [group,rows] of Object.entries(controls))for(let [key] of rows)for(let a of (single.includes(group)?['']:axes))neutral[key+a]=0;
const mirror=values=>Object.fromEntries(Object.entries(values).flatMap(([k,v])=>axes.map(s=>[k+s,v])));
const stance={...mirror({arm:6,spread:7,bend:12,hip:10,knee:18,ankle:-8,wide:4,grip:28,foot:8}),lean:5,look:6,tailLift:9};
const ascent={...mirror({spread:16,bend:-10,grip:60,ankle:32}),lift:.68,look:32,neck:9,tailLift:14};
const flight={...mirror({arm:-7,bend:-32,wrist:-14,grip:62,ankle:12,toe:5,spread:3}),neck:30,look:51,flight:1,lift:.02};
const bank={...flight,bank:-12,rollHead:10,yawHead:11,armL:-15,tailSwing:15};
const charge={...stance,neck:9,look:17,jaw:20,lean:-5,armR:-13,armL:-9,charge:.94};
const mega={...stance,look:10,neck:1,jaw:34,lean:8,spreadR:13,armR:0,armL:13,mega:1,charge:1};
const laser={...stance,twist:-12,yawHead:7,look:7,laser:1,bendR:28,tailSwing:-25};
const vent={...stance,hatch:100,spreadL:21,spreadR:21,armL:-14,armR:-14,lean:-4};
const plasma={...vent,heat:1,plasma:1,lean:2,hipL:15,hipR:15,ankleL:-3,ankleR:-3};
const aim={...stance,...mirror({arm:39,spread:0,bend:13,grip:82,roll:0,swing:-5}),lean:2};
const hooks={...aim,shock:1,anchor:1};
const roar={...stance,lean:-9,neck:8,look:19,armL:16,spreadL:30,armR:5,spreadR:25,twist:-13,yawHead:9,jaw:39,tailLift:28,tailSwing:-34};
const moves=[
 ['Flight','飛行',flight,[[.48,stance],[.68,ascent],[.88,flight],[.75,flight],[1.13,bank],[1.2,{...flight,bank:7,tailSwing:-10}],[.76,flight],[.94,ascent],[.56,stance],[.48,{}]]],
 ['Mega Buster','超級破壞光線',mega,[[.43,stance],[.85,charge],[.24,{...mega,mega:0}],[.16,mega],[.22,{...mega,lean:5}],[1.1,mega],[.26,{...mega,mega:0,charge:.3}],[.56,stance]]],
 ['Twin lasers','雙眼雷射',laser,[[.44,stance],[.39,{...laser,laser:0}],[.11,laser],[.46,{...laser,yawHead:14}],[.12,{...laser,laser:0}],[.23,{...laser,laser:0,twist:15}],[.11,{...laser,twist:15}],[.53,{...laser,twist:8,yawHead:-3}],[.16,{...laser,laser:0}],[.54,stance]]],
 ['Plasma Grenade','電漿榴彈',plasma,[[.42,stance],[.56,vent],[.7,{...vent,heat:1}],[.18,plasma],[.26,{...plasma,lean:-5}],[.87,plasma],[.22,{...vent,heat:.5}],[.32,vent],[.61,stance]]],
 ['Shock anchors','電擊錨',hooks,[[.48,stance],[.53,aim],[.21,{...hooks,shock:0}],[.28,hooks],[.93,hooks],[.18,{...hooks,shock:0}],[.42,aim],[.64,stance]]],
 ['Roar','咆哮',roar,[[.52,{...stance,lean:16,look:-6,armR:26}],[.36,roar],[.72,{...roar,yawHead:-12,jaw:34}],[.53,{...roar,twist:9,tailSwing:35,look:14}],[.35,{...roar,look:4,jaw:20}],[.62,stance]]]
];
let pose={...neutral},movie=null,loop=false,frozen=false,audioCtx,muted=true;
function sound(low=90,high=40,seconds=.22,gain=.08){
 if(muted||!window.AudioContext)return;
 const ctx=audioCtx??=new AudioContext();if(ctx.state==='suspended')ctx.resume();
 const o=ctx.createOscillator(),g=ctx.createGain(),t=ctx.currentTime;
 o.type='triangle';o.frequency.setValueAtTime(low,t);o.frequency.exponentialRampToValueAtTime(high,t+seconds);
 g.gain.setValueAtTime(.001,t);g.gain.exponentialRampToValueAtTime(gain,t+.009);g.gain.exponentialRampToValueAtTime(.0001,t+seconds);
 o.connect(g);g.connect(ctx.destination);o.start();o.stop(t+seconds)
}
function stop(){
 movie=null;frozen=false;syncMovie()
}
function edit(){
 stop();pose.framed=0;for(const k of effects)pose[k]=0
}
function start(id){
 stop();
 const frames=id===-1?[[.54,{}]]:moves[id][3];
 movie={id,frames,total:frames.reduce((v,f)=>v+f[0],0),initial:{...pose},t:0,prev:performance.now(),event:-1};
 sound(75,210,.36);syncMovie();drawSoon()
}
function step(now){
 if(!movie||frozen)return;
 const m=movie;
 m.t+=Math.min(.12,Math.max(0,(now-m.prev)/1000));m.prev=now;
 if(m.t>=m.total){
  Object.assign(pose,neutral,m.frames.at(-1)[1]);apply(pose);
  if(loop&&m.id>=0){start(m.id);return}stop();syncValues();return;
 }
 let time=m.t,i=0;
 while(time>m.frames[i][0])time-=m.frames[i++][0];
 const [span,end]=m.frames[i],f=smooth(time/span),prev=i?m.frames[i-1][1]:m.initial;
 for(let key in neutral)pose[key]=(prev[key]||0)*(1-f)+(end[key]||0)*f;
 if(m.id>=1&&m.id<=4)pose.framed=Math.max(pose.framed,smooth(clamp(Math.min(m.t,m.total-m.t)/.78,0,1)));
 pose.phase=m.t;apply(pose);
 if(m.event!==i){
  m.event=i;
  if(end.laser&&!prev.laser)sound(1780,290,.49,.14);
  if(end.mega&&!prev.mega||end.plasma&&!prev.plasma){sound(250,30,1.45,.38);sound(1050,173,1.16,.16)}
  if(end.charge&&!prev.charge||end.heat&&!prev.heat)sound(120,800,.92,.11);
  if(end.anchor!==prev.anchor)sound(450,58,.26,.16);
  if(end.flight||end.lift)sound(80,190,span,.14);
  if(end===roar)for(const f of [92,94,187,273,361])sound(f*2.4,f*.71,1.76,.104)
 }
 $('#bar').style.transform='scaleX('+m.t/m.total+')';syncValues()
}
function freeze(){
 if(!movie)return;
 frozen=!frozen;movie.prev=performance.now();syncMovie();drawSoon()
}

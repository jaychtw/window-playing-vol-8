'use strict';
const $=s=>document.querySelector(s), T=THREE, rad=Math.PI/180, clamp=(a,b,c)=>Math.min(c,Math.max(b,a)), smooth=t=>t*t*(3-2*t);
const V=(...args)=>new T.Vector3(...args), stage=$('#stage'), canvas=$('#view');
const scene=new T.Scene(),camera=new T.PerspectiveCamera(31,1,.05,70), renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:true});
renderer.outputEncoding=T.sRGBEncoding;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.86;
const bones={},rig=new T.Group(),solids=[],fx=[],floor=new T.Group(),axes=['L','R'];
scene.add(rig,floor);
function studio(){
 const room=new T.Scene(), box=new T.PlaneGeometry(1,1);
 room.background=new T.Color(.068,.084,.112);
 function card(p,w,h,power,color=[1,1,1]){
  const mat=new T.MeshBasicMaterial({color:new T.Color(...color).multiplyScalar(power),side:T.DoubleSide});
  const face=new T.Mesh(box,mat);face.position.set(...p);face.lookAt(0,0,0);face.scale.set(w,h,1);room.add(face)
 }
 card([-4,4,3],4,5,3.1);card([5,1,1],1.5,6,3.3);card([0,5,-2],7,3,3.6);card([1,0,5],3,1.9,.65);card([-4,1,-3],2,6,2.7);card([0,-4,0],7,8,.3);
 const gen=new T.PMREMGenerator(renderer);scene.environment=gen.fromScene(room,.035).texture;gen.dispose();
}
studio();
const lamps=[];
function sun(c,w,x,y,z){let l=new T.DirectionalLight(c,w);l.position.set(x,y,z);scene.add(l);lamps.push([l,w])}
sun(0xfff0df,1.75,-4,7,4);sun(0xc7dbff,.72,4,3,2);sun(0xfff1dd,1.95,1,5,-5);sun(0xffeee2,.45,0,0,4);
function gradient(glow){
 const c=document.createElement('canvas');c.width=c.height=128;const ctx=c.getContext('2d'),g=ctx.createRadialGradient(64,64,0,64,64,64);
 for(let [r,v] of [[0,1],[.18,.72],[.43,.34],[.7,.1],[1,0]])g.addColorStop(r,'rgba('+(glow?'255,255,255':'15,24,39')+','+v+')');
 ctx.fillStyle=g;ctx.fillRect(0,0,128,128);return new T.CanvasTexture(c);
}
const haze=gradient(true),shade=gradient(false);
function shadow(w,d,opacity,x=0,z=0){
 const o=new T.Mesh(new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({transparent:true,map:shade,depthWrite:false,opacity,toneMapped:false}));o.rotation.x=-Math.PI/2;o.position.set(x,0,z);floor.add(o);return o;
}
shadow(6.5,3.5,.32,.24,-.13);shadow(4.1,1.7,.19,0,.08);
const contacts=axes.map(()=>shadow(1.85,2.05,.69));
const finishes=[null,[.48,.51,.535,.85,.315],[.66,.7,.74,.86,.246],[.23,.264,.302,.82,.325],[.048,.061,.083,.72,.36],[.009,.011,.016,.19,.49],[.7,.054,.001,.32,.25],[1,.38,.002,.33,.24],[.5,.53,.56,.84,.31],[.25,.018,.002,.25,.29],[.06,.094,.14,.67,.35]];
const paints=finishes.map(a=>a&&new T.MeshStandardMaterial({color:new T.Color(...a.slice(0,3)),metalness:a[3],roughness:a[4],vertexColors:true}));
const zones=['eyes','back','reactor','jets'];
const lights={power:82,pulse:false,dim:false,eyes:true,back:false,reactor:true,jets:false};
const stageMarks=new T.Group();floor.add(stageMarks);
function dial(radius,width,opacity,color,start=0,length=2*Math.PI){
 const mesh=new T.Mesh(new T.RingGeometry(radius,radius+width,192,1,start,length),new T.MeshBasicMaterial({color,opacity,transparent:true,depthWrite:false,side:T.DoubleSide}));
 mesh.rotation.x=-Math.PI/2;stageMarks.add(mesh)
}
dial(1.72,.008,.3,0x6c8293);dial(1.83,.006,.22,0x6c8293);
for(let j=0;j<4;j++)dial(1.745,.034,.56,0xc74924,j*Math.PI/2-.065,.13);
const ticks=[];
for(let j=0;j<120;j++){
 const a=j*Math.PI/60;
 for(const r of [j%5?1.79:1.755,1.83])ticks.push(V(r*Math.cos(a),0,r*Math.sin(a)))
}
stageMarks.add(new T.LineSegments(new T.BufferGeometry().setFromPoints(ticks),new T.LineBasicMaterial({color:0x6e8092,transparent:true,opacity:.52})));
async function loadFigure(){
 const res=await fetch('assets/mg93.bin');if(!res.ok)throw Error(res.statusText);
 const bytes=await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),data=new DataView(bytes);
 let i=4+data.getUint32(0,true);
 const [map,parts]=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,4,i-4)));
 for(const [n,[parent,p]] of Object.entries(map)){
  const b=bones[n]=new T.Group();b.name=n;b.userData.p=V(...p);
 }
 for(const [n,[parent,p]] of Object.entries(map)){
  const b=bones[n];b.position.copy(b.userData.p);if(parent)b.position.sub(bones[parent].userData.p);
  b.userData.base=b.position.clone();(bones[parent]||rig).add(b);
 }
 for(const [n,m,count,num] of parts){
  const ao=new Uint8Array(count*3),pos=new Float32Array(count*3),norm=new Int8Array(count*3),ids=count<65536?new Uint16Array(num):new Uint32Array(num);
  for(let j=0;j<pos.length;j+=3){
   for(let k=0;k<3;k++)pos[j+k]=data.getInt16(i+k*2,true)/6000;
   for(let k=0;k<3;k++)norm[j+k]=data.getInt8(i+6+k);ao.fill(data.getUint8(i+9),j,j+3);i+=10;
  }
  const wide=count>=65536;
  for(let j=0;j<num;j++){ids[j]=wide?data.getUint32(i,true):data.getUint16(i,true);i+=wide?4:2}
  const g=new T.BufferGeometry();
  g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('normal',new T.BufferAttribute(norm,3,true));
  g.setAttribute('color',new T.BufferAttribute(ao,3,true));g.setIndex(new T.BufferAttribute(ids,1));
  const o=new T.Mesh(g,paints[m]);bones[n].add(o);solids.push(o)
 }
 if(i!==bytes.byteLength)throw Error('Incomplete geometry');
 buildEffects();
}
// All effects are children of the corresponding moving emitter.
function mount(n,p){
 const b=bones[n],g=new T.Group();g.position.copy(V(...p).sub(b.userData.p));b.add(g);return g
}
function glow(parent,c,w){
 const a=new T.Sprite(new T.SpriteMaterial({map:haze,color:c,transparent:true,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false}));
 a.scale.setScalar(w);parent.add(a);return a
}
function shaft(group,r0,r1,length,mat){
 const g=new T.CylinderGeometry(r1,r0,length,24,24, true);g.rotateX(Math.PI/2);g.translate(0,0,length/2);
 const o=new T.Mesh(g,mat);group.add(o);return o
}
const basic=color=>new T.MeshBasicMaterial({color,toneMapped:false});
function rayFX(parent,id,width,length,colors){
 const g=new T.Group();parent.add(g);
 const core=shaft(g,width*.53,width,length,basic(0xffffff));
 const coords=core.geometry.attributes.position,tints=[];
 for(let i=0;i<coords.count;i++){
  const f=clamp(coords.getZ(i)/length,0,1)*(colors.length-1),j=Math.floor(f);
  const c=new T.Color(colors[j]).lerp(new T.Color(colors[Math.min(j+1,colors.length-1)]),f-j);
  tints.push(...c.toArray())
 }
 core.geometry.setAttribute('color',new T.Float32BufferAttribute(tints,3));core.material.vertexColors=true;
 for(let i=0;i<4;i++){
  const m=core.material.clone();m.transparent=true;m.opacity=.29-i*.06;m.depthWrite=false;
  const o=new T.Mesh(core.geometry,m);o.scale.set(1.3+i*.43,1.3+i*.43,1);g.add(o)
 }
 // A visible rim and granular corona distinguish the Mega Buster from the eye rays.
 const corona=[];
 if(id==='mega'){
  const geo=new T.IcosahedronGeometry(width*.4,1);
  for(let i=0;i<32;i++){
   const shard=new T.Mesh(geo,basic([0x8aeaff,0xc8f8ff,0x33baff,0x559bff][i%4]));
   g.add(shard);corona.push(shard)
  }
 }
 const end=glow(g,colors.at(-1),width*11);end.position.z=length;
 const tip=new T.Mesh(new T.SphereGeometry(width*1.44,20,14),basic(colors.at(-1)));tip.position.z=length;g.add(tip);
 const sparks=[];
 for(let j=0;j<7;j++){
  const line=new T.Line(new T.BufferGeometry().setFromPoints(Array.from({length:37},()=>V())),new T.LineBasicMaterial({color:j%2?0xffffff:colors[j%colors.length],toneMapped:false,transparent:true,opacity:.84}));line.frustumCulled=false;
  sparks.push(line.geometry.attributes.position);g.add(line)
 }
 fx.push((p,t)=>{
  const k=p[id];g.visible=k>.002;if(!g.visible)return;
  const r=(.95+.05*Math.cos(t*49))*Math.pow(k,.38);g.scale.set(r,r,clamp(k*1.55,0,1));
  corona.forEach((o,i)=>{
   const a=2.4*i+t*6,d=width*(1.65+.44*Math.sin(i+t*22));
   o.position.set(d*Math.sin(a),d*Math.cos(a),length-width*(i%8)*.68);
   o.scale.setScalar(.68+.47*Math.cos(i+t*31))
  });
  sparks.forEach((a,j)=>{
   for(let i=0;i<37;i++){
    const ang=i*.49+j*2.4+t*9,dist=width*(.7+i*.033)*(.8+.32*Math.cos(i*14+t*49+j*25));
    a.setXYZ(i,Math.sin(ang)*dist,Math.cos(ang)*dist,i*length/36)
   }a.needsUpdate=true
  })
 })
}
function buildEffects(){
 const mouth=mount('Head',[0,3.683,.646]);mouth.rotation.x=.035;
 rayFX(mouth,'mega',.092,3.45,[0xffac14,0xfffc59,0xff7959,0xffe0cb,0xe7faff,0x55daff,0x1996ff]);
 const flame=glow(mouth,0xff9921,.75);flame.position.z=.105;
 const port=mount('Spine',[0,2.39,.44]);rayFX(port,'plasma',.128,3.15,[0xffffad,0xffba2f,0xff5e1d,0xff391c]);
 const burst=glow(port,0xff6100,.86);
 const bulb=new T.PointLight(0xffad28,0,1.7);mouth.add(bulb);bulb.position.z=.22;
 const belly=new T.PointLight(0xff6611,0,1.5);port.add(belly);belly.position.z=.25;
 fx.push(p=>{bulb.intensity=3*p.charge;belly.intensity=3*p.heat;flame.material.opacity=p.charge;burst.material.opacity=p.heat});
 axes.forEach((side,i)=>{
  const s=i?-1:1,eye=mount('Head',[s*.119,4.05,.475]);eye.rotation.x=.065;
  rayFX(eye,'laser',.023,3.7,[0xff5a15,0xffb000,0xffde00]);
  const lens=glow(eye,0xff5900,.26);
  const wire=mount('Elbow.'+side,[s*1.022,2.152,.235]);wire.rotation.x=.86;
  const cable=shaft(wire,.013,.013,2.9,paints[3].clone());cable.material.vertexColors=false;
  const hook=new T.Group();wire.add(hook);
  const dark=new T.MeshStandardMaterial({color:0x404b55,metalness:.78,roughness:.35});
  shaft(hook,.05,.05,.14,dark);
  shaft(hook,.086,0,.19,dark).position.z=.12;
  for(let j=0;j<4;j++){const bar=new T.Mesh(new T.BoxGeometry(.025,.145,.07),dark);bar.rotation.z=j*Math.PI/2;bar.position.set(.043*Math.sin(j*1.57),.043*Math.cos(j*1.57),.12);hook.add(bar)}
  const zap=glow(hook,0x67cfff,.55);
  const jets=[mount('Spine',[s*.453,2.5,-.472]),mount('Hip.'+side,[s*.52,1.36,-.454])].map(g=>glow(g,0x61cdff,.6));
  fx.push((p,t,k)=>{
   lens.material.opacity=.58*k*lights.eyes+p.laser;
   wire.visible=p.anchor>.003;cable.scale.z=p.anchor;hook.position.z=2.9*p.anchor;zap.material.opacity=p.shock*(.7+.3*Math.cos(t*51));
   for(let j of jets)j.material.opacity=(p.flight*.95+Number(lights.jets)*k)*.76
  })
 })
}
function illuminate(t){
 const p=current,k=lights.power*.01*(lights.pulse?.66+.34*Math.sin(t*.003):1);
 const eye=Math.max(lights.eyes*k,p.laser);
 paints[6].emissive.setRGB(1.8*eye,.083*eye,.002);paints[7].emissive.setRGB(3*eye,1.04*eye,.02*eye);
 const fins=Math.max(lights.back*k,p.charge*(.73+.27*Math.sin(p.phase*28)));
 paints[8].emissive.setRGB(.32*fins,1.42*fins,2.3*fins);
 const core=Math.max(lights.reactor*k,p.heat);
 paints[9].emissive.setRGB(2.3*core,.23*core,.015*core);
 const j=Math.max(lights.jets*k,p.flight);paints[10].emissive.setRGB(.18*j,.95*j,2.3*j);
 const strength=lights.dim?.145:1;
 for(const [l,w] of lamps)l.intensity=w*strength;
 for(const m of paints)if(m)m.envMapIntensity=.89*strength;
 for(const fn of fx)fn(p,p.phase,k)
}
let current,tilesMode=false;
function apply(p){
 current=p;
 const turn=(n,x=0,y=0,z=0)=>bones[n].rotation.set(x*rad,y*rad,z*rad,'ZYX');
 turn('Pelvis',p.flight*78,0,p.bank);turn('Spine',p.lean,p.twist,p.tilt);
 turn('Neck',-p.neck);turn('Head',-p.look,p.yawHead,p.rollHead);turn('Jaw',p.jaw);
 for(let i=0;i<7;i++){
  turn('Tail'+i,p.tailLift*[.4,.25,.16,.1,.06,.02,.01][i]-p.flight*[14,8,8,8,7,5,4][i],
    p.tailSwing*[.32,.25,.18,.12,.08,.04,.01][i]+(i>=3?p.tip*.25:0),0)
 }
 axes.forEach((a,j)=>{
  const s=j?-1:1,u='.'+a,v=k=>p[k+a];
  const door=bones['Shutter'+u];door.position.copy(door.userData.base).add(V(s*.155*p.hatch/100,0,-.028*p.hatch/100));
  turn('Shoulder'+u,-v('arm'),s*v('swing'),s*v('spread'));
  turn('Elbow'+u,-v('bend'),s*v('roll'));turn('Wrist'+u,-v('wrist'),s*v('turn'));
  const grip=v('grip')/100;
  for(let i=0;i<4;i++){turn('Claw'+i+u,0,-s*44*grip);turn('Tip'+i+u,0,-s*53*grip)}
  turn('Thumb'+u,29*grip);
  turn('Hip'+u,-v('hip'),s*v('yaw'),s*v('wide'));turn('Knee'+u,v('knee'));turn('Patella'+u,v('knee')*.52);
  turn('Ankle'+u,v('ankle'),s*v('foot'),-s*v('wide'));turn('Toe'+u,v('toe'))
 });
 rig.position.y=0;rig.updateMatrixWorld(true);
 const feet=axes.map(a=>{
  const ankle=bones['Ankle.'+a],toe=bones['Toe.'+a];
  const samples=[];
  for(const x of [-.26,0,.26]){
   samples.push(V(x,-.26,x?-.29:-.37).applyMatrix4(ankle.matrixWorld),V(x,-.13,x?.36:.41).applyMatrix4(toe.matrixWorld),V(x,-.13,-.04).applyMatrix4(toe.matrixWorld))
  }
  return [Math.min(...samples.map(x=>x.y)),ankle.getWorldPosition(V())]
 });
 const low=Math.min(...feet.map(f=>f[0]),...Array.from({length:7},(_,i)=>bones['Tail'+i].getWorldPosition(V()).y-[.37,.33,.28,.23,.18,.14,.10][i]));
 rig.position.y=Math.max(-low,-.16+.34*p.flight)+p.lift;
 feet.forEach(([height,v],i)=>{contacts[i].position.set(v.x,.001,v.z+.15);contacts[i].material.opacity=.76*Math.exp(-5*(height+rig.position.y))});
 rig.updateMatrixWorld(true)
}
const home=()=>({yaw:.67,pitch:.135,zoom:1,x:0,y:0});
let view=home(),W=1,H=1,ready=false;
function project(){
 const p=current,f=p.flight,a=camera.aspect;
 // Reserve space on the firing side without changing the player's orbit.
 const aiming=tilesMode?0:p.framed,air=clamp(p.lift*2,0,1);
 const target=V(0,2.025+f*.21+p.lift*.71+aiming*.27,0);
 const half=Math.max(2.66-.52*f+.51*air+.45*aiming,(1.61+1.19*f+1.74*aiming)/a);
 const dist=half/Math.tan(camera.fov*rad*.5)/view.zoom;
 const yaw=view.yaw+f*.49;
 camera.position.copy(V().setFromSphericalCoords(dist,Math.PI/2-view.pitch,yaw)).add(target);
 camera.lookAt(target);
 camera.translateX(-view.x*dist/H*.55-aiming*1.41*Math.sin(yaw));camera.translateY(view.y*dist/H*.55);camera.updateMatrixWorld();
}
function render(t=performance.now()){
 project();illuminate(t);renderer.render(scene,camera)
}
function resize(){
 W=stage.clientWidth;H=stage.clientHeight;camera.aspect=W/H;camera.updateProjectionMatrix();
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.85));renderer.setSize(W,H,false);
 if(ready)drawSoon()
}
new ResizeObserver(resize).observe(stage);

const thumbnails=[];
function makeThumbnails(){
 const saved=view;tilesMode=true;
 renderer.setPixelRatio(1);renderer.setSize(352,222,false);
 camera.aspect=352/222;camera.updateProjectionMatrix();floor.visible=false;
 for(let i=0;i<moves.length;i++){
  view={yaw:[.79,.77,-.64,.64,-.68,.78][i],pitch:[.14,.07,.12,.22,.24,.09][i],
    x:[0,.23,-.19,.18,-.17,.07][i]*H,y:[0,.32,.32,.14,.19,.51][i]*H,zoom:[1.14,1.63,1.67,1.48,1.42,2.08][i]};
  apply({...neutral,...moves[i][2]});render();
  thumbnails.push(canvas.toDataURL('image/png'))
 }
 tilesMode=false;floor.visible=true;view=saved;apply(pose);resize()
}

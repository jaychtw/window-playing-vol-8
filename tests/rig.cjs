// Headless rig and input regression tests. Three's scene graph is real, GPU and DOM are stubs.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('Window-Playing-VIII.html','utf8');
assert(html.includes(fs.readFileSync('assets/mg93.bin').toString('base64')));
const nodes=new Map();
const el=()=>({dataset:{},style:{},classList:{toggle(){}},clientWidth:960,clientHeight:690,
 getContext:()=>({createRadialGradient:()=>({addColorStop(){}}),fillRect(){}}),
 setAttribute(){},append(){},replaceChildren(){},querySelectorAll:()=>[],getBoundingClientRect:()=>({left:0,top:0}),
 setPointerCapture(){},toDataURL:()=>'data:image/png,'});
const document={body:el(),documentElement:{},querySelector(s){if(!nodes.has(s))nodes.set(s,el());return nodes.get(s)},querySelectorAll:()=>[],createElement:el};
const THREE={...require('../assets/three.min.js'),WebGLRenderer:class{render(){} setPixelRatio(){} setSize(){}},PMREMGenerator:class{dispose(){}fromScene(){return {}}}};
const ctx=vm.createContext({THREE,document,devicePixelRatio:1,ResizeObserver:class{observe(){}},requestAnimationFrame:()=>1,console,performance,Response,DecompressionStream,TextDecoder,atob,assert,save:obj=>{if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(obj))}});
const run=s=>vm.runInContext(s,ctx);
for(const [,src] of [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].slice(1))run(src);
(async()=>{
 for(let i=0;i<200&&!run('ready');i++)await new Promise(r=>setTimeout(r,10));
 run(`
 assert(ready);assert.equal(thumbnails.length,6);assert.equal(moves.length,6);
 console.log(Object.keys(bones).length,'bones',solids.length,'parts',solids.reduce((sum,o)=>sum+o.geometry.index.count/3,0),'triangles');
 for(const action of [mega,laser,roar]){
  apply({...neutral,...action});scene.updateMatrixWorld(true);
  for(const x of [-.119,.119]){
   const start=V(x,.276,.60).applyMatrix4(bones.Head.matrixWorld),dir=V(0,0,-1).transformDirection(bones.Head.matrixWorld);
   const pick=new T.Raycaster(start,dir).intersectObjects(solids)[0];
   assert(pick.object.material===paints[6]);assert(Math.abs(.80-pick.distance-.448)<.005);
  }
  if(action===mega){
   for(const y of [-.048,0,.048]){
    const start=V(0,3.623+y-3.74,.646-.20).applyMatrix4(bones.Head.matrixWorld),dir=V(0,-.035,1).transformDirection(bones.Head.matrixWorld);
    assert(!new T.Raycaster(start,dir,0,.16).intersectObjects(solids).length)
   }
  }
 }
 const states={},timeline=[];
 function take(label='',dt=0){
  const frame={label,dt,base:rig.position.y,bones:{}};
  for(const [key,b] of Object.entries(bones))frame.bones[key]=[...b.position.clone().sub(b.userData.base).toArray(),...b.quaternion.toArray()];
  timeline.push(frame)
 }
 apply(neutral);take('Rest');
 for(const [id,move] of [...moves, ['Rest','',{}]].entries()){
  const p={...neutral,...move[2]};apply(p);render(100);scene.updateMatrixWorld(true);
  states[move[0]]=Object.fromEntries(Object.entries(bones).map(([n,b])=>[n,b.matrixWorld.toArray()]));
  const bounds=new T.Box3(),screen=new T.Box3();
  for(const o of solids){
   const a=o.geometry.attributes.position;
   for(let j=0;j<a.count;j++){
    const v=V().fromBufferAttribute(a,j).applyMatrix4(o.matrixWorld);
    bounds.expandByPoint(v);screen.expandByPoint(v.project(camera))
   }
  }
  console.log(move[0],'floor',bounds.min.y.toFixed(3),'screen',...[screen.min.x,screen.max.x,screen.min.y,screen.max.y].map(v=>v.toFixed(2)));
  assert(bounds.min.y>-.09);
  if(id===0)assert(bounds.min.y>.6);
  if(id===moves.length)break;
  start(id);freeze();step(performance.now()+1000);assert.equal(movie.t,0);freeze();
  for(let i=0;movie&&i<240;i++){
   step(movie.prev+50);render();
   assert(Object.values(pose).every(Number.isFinite));
   assert(solids.every(o=>o.matrixWorld.elements.every(Number.isFinite)))
  }
  assert(!movie);
  apply(neutral);take(move[0],.7);
  for(const [span,preset] of move[3]){
   apply({...neutral,...preset});take('',span)
  }
  apply(neutral);take('',.55);
 }
 save({states,timeline});
 // Sample camera-space bounds and weapon paths during both mobile and desktop playback.
 for(let a of [.83,1.12,1.4,1.8]){
  camera.aspect=a;camera.updateProjectionMatrix();
  for(let id=0;id<6;id++){
   pose={...neutral};start(id);
   const area=new T.Box3(),rays=new T.Box3();
   for(let f=0;movie&&f<140;f++){
    step(movie.prev+100);render();scene.updateMatrixWorld();
    for(const o of solids){
     const attr=o.geometry.attributes.position;
     for(let j=0;j<attr.count;j+=29)area.expandByPoint(V().fromBufferAttribute(attr,j).applyMatrix4(o.matrixWorld).project(camera))
    }
    if(pose.mega>.97||pose.laser>.97||pose.plasma>.97||pose.anchor>.97){
     rig.traverseVisible(o=>{
      if(o.isMesh&&!solids.includes(o)){
       let attr=o.geometry.attributes.position;
       for(let j=0;j<attr.count;j+=8)rays.expandByPoint(V().fromBufferAttribute(attr,j).applyMatrix4(o.matrixWorld).project(camera))
      }
     })
    }
   }
   if(id>0&&id<5){assert(!rays.isEmpty());area.union(rays)}
   for(const v of [area.min,area.max])assert(Math.max(Math.abs(v.x),Math.abs(v.y))<1,moveLabel(id,a,v))
  }
 }
 function moveLabel(id,a,v){return [moves[id][0],a,v.x,v.y].join(' ')}
 console.log('Sampled framing at 4 viewport ratios');
 
 start(-1);for(let i=0;movie&&i<20;i++)step(movie.prev+80);
 assert.equal(pose.jaw,0);assert.equal(pose.flight,0);
 $('#pose').onclick();assert.equal(markers.length,16);
 for(const [id,rows] of Object.entries(controls)){
  part=id;panel();for(const [k,,,min,max] of rows){
   pose[key(k)]=max;apply(pose);assert(solids.every(o=>o.matrixWorld.elements.every(Number.isFinite)));
   pose[key(k)]=min;apply(pose);pose[key(k)]=0
  }
 }
 apply(pose);render();
 // Pick visible geometry with the actual raycaster, without a joint overlay.
 const pointer=V(0,.3,.22).applyMatrix4(bones.Head.matrixWorld).project(camera);
 assert.equal(hit({clientX:(pointer.x+1)*W/2,clientY:(1-pointer.y)*H/2}),'Head');
 for(const [name,field] of [['Head','look'],['Jaw','jaw'],['Shoulder.L','armL'],['Tail4','tailLift']]){
  stage.onpointerdown({target:{dataset:{bone:name}},clientX:55,clientY:160,button:0,pointerId:1});
  stage.onpointermove({clientX:58,clientY:name==='Jaw'?220:100,pointerId:1});stage.onpointerup({pointerId:1});
  assert(pose[field]>0,name)
 }
 const zoomBefore=view.zoom;
 stage.onpointerdown({clientX:1,clientY:1,button:0,pointerId:1,target:{dataset:{}}});
 stage.onpointerdown({clientX:71,clientY:1,button:0,pointerId:2,target:{dataset:{}}});
 stage.onpointermove({clientX:110,clientY:1,pointerId:2});
 assert(view.zoom>zoomBefore&&view.x>0);
 stage.onpointerup({pointerId:2});stage.onpointerup({pointerId:1});
 $('#fit').onclick();assert.equal(view.zoom,1);assert.equal(view.x,0);
 $('#lights').onclick();$('#all').onclick();assert(zones.every(z=>lights[z]));$('#dim').onclick();render();
 $('#lang').onclick();assert.equal(document.documentElement.lang,'zh-Hant');
 $('#actions').onclick();$('#loop').onclick({currentTarget: $('#loop')});start(1);movie.t=movie.total;step(movie.prev+20);assert(movie&&movie.t===0);
 console.log('Passed offline decode, presets, pause, reset, articulation, drag handling, lights, language and loop');
 `);
})().catch(e=>{console.error(e.stack.slice(-1400));process.exitCode=1})

// How data/ was made: the shapes, sign pictures and route of the first 3D version of the walk, which ran live in the browser.
// That version is in the history: git worktree add ../old 7a7569d, serve it on port 8123, then: node export-web-model.js OUTPUT_FOLDER
const {chromium}=require('playwright');const fs=require('fs');const D=process.argv[2].replace(/\/*$/,'/');fs.mkdirSync(D+'tex',{recursive:true});
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1180,height:760}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>/warn|error/.test(m.type())&&!/ERR_FAILED|GPU stall/.test(m.text())&&console.log(m.type(),m.text().slice(0,300)));
await p.addInitScript(()=>{window.__K=3;localStorage.siteLang='en'});
await p.route(u=>!u.href.startsWith('http://localhost')&&!/^(blob|data)/.test(u.href),r=>r.abort());
const patch=(glob,list)=>p.route(glob,async r=>{const x=await r.fetch();let t=await x.text();for(const [a,c] of list){if(!t.includes(a))console.log('NO MATCH',a.slice(0,60));t=t.replace(a,c)}await r.fulfill({response:x,body:t})});
await patch('**/directions-kit.js',[
 ['    canvas.width = w;\n    canvas.height = h;\n    draw(canvas.getContext("2d"), w, h);','    const K=window.__K;canvas.width=w*K;canvas.height=h*K;const c0=canvas.getContext("2d");c0.scale(K,K);draw(c0,w,h);'],
 ['  return {\n    scene, rand, M,','  window.__M=M;\n  return {\n    scene, rand, M,'],
 ['export function mergeStatic(root) {','export function mergeStatic(root) {\n  return;']]);
await patch('**/directions-street.js',[['  const trunk = fuse([','  window.__trees=trees;window.__shrubs=shrubs;window.__art=art;\n  const trunk = fuse([']]);
await patch('**/directions-scene.js',[
 ['  scene.add(front);','  scene.add(front);window.__w={scene,front,entranceDoor,badges,T};'],
 ['  const api = {','  window.__route={ROUTE,stops,poses:stops.map(u=>{const q=poseAt(u);return{eye:q.eye.toArray(),look:q.look.toArray()}}),path:Array.from({length:901},(_,i)=>{const q=poseAt(i/900);return[...q.eye.toArray(),...q.look.toArray()]}),effort,arrows:Array.from(arrows.instanceMatrix.array),line:linePoints.map(v=>v.toArray()),pins:[0,1,2,3,4].map(i=>pinSpot(i).toArray())};window.__over=(w,h)=>{const s=[width,height,camera.aspect,camera.fov];width=w;height=h;camera.aspect=w/h;camera.fov=w/h<1.2?62:52;const o=overviewPose();const r={eye:o.eye.toArray(),look:o.look.toArray(),fov:camera.fov};[width,height,camera.aspect,camera.fov]=s;return r};\n  const api = {']]);
await p.goto('http://localhost:8123/directions/');await p.locator('.route-player').scrollIntoViewIfNeeded();
await p.waitForSelector('[data-route-stage]:not(.is-loading)',{timeout:50000});await p.waitForTimeout(800);
const head=await p.evaluate(()=>{
 const {scene,front,T}=window.__w;const names=new Map();for(const [k,m] of Object.entries(window.__M))names.set(m.uuid,k);
 const mats={};let n=0;const nameOf=m=>{if(!names.has(m.uuid)){names.set(m.uuid,'m'+(n++)+'_'+(m.color?m.color.getHexString():''))}const k=names.get(m.uuid);
  if(!mats[k]){const c=m.color?m.color.getHexString():'ffffff';mats[k]={color:c,type:m.type,map:m.map&&m.map.image?[m.map.image.width,m.map.image.height]:null,repeat:m.map?m.map.repeat.toArray():null,opacity:m.opacity,emissive:m.emissive?m.emissive.getHexString():null}}return k};
 const parts=new Map();const inst=[];scene.updateMatrixWorld(true);front.updateMatrixWorld(true);
 const walk=(o,inFront,door)=>{for(const c of o.children){const f=inFront||c===front;const d=door||(c===window.__w.entranceDoor);
  if(c.isInstancedMesh){const g=c.geometry.index?c.geometry.toNonIndexed():c.geometry;inst.push({name:nameOf(c.material),front:f,count:c.count,matrix:Array.from(c.instanceMatrix.array.slice(0,c.count*16)),color:c.instanceColor?Array.from(c.instanceColor.array.slice(0,c.count*3)):null,position:Array.from(g.attributes.position.array),uv:Array.from(g.attributes.uv.array)})}
  else if(c.isMesh){const k=(d?'door:':f?'front:':'')+nameOf(c.material);const g=(c.geometry.index?c.geometry.toNonIndexed():c.geometry.clone()).applyMatrix4(c.matrixWorld);
   if(!parts.has(k))parts.set(k,{pos:[],nor:[],uv:[],off:[]});const q=parts.get(k);q.off.push(q.pos.length/3);
   for(const v of g.attributes.position.array)q.pos.push(v);for(const v of g.attributes.normal.array)q.nor.push(v);
   if(g.attributes.uv)for(const v of g.attributes.uv.array)q.uv.push(v);else for(let i=0;i<g.attributes.position.count*2;i++)q.uv.push(0);}
  walk(c,f,d)}};
 walk(scene,false,false);
 const chunks=[];let at=0;const list=[];
 for(const [k,q] of parts){const e={key:k,verts:q.pos.length/3,off:q.off};for(const a of ['pos','nor','uv']){const f=new Float32Array(q[a]);e[a]=[at,f.length];chunks.push(f);at+=f.length}list.push(e)}
 const all=new Float32Array(at);let o=0;for(const f of chunks){all.set(f,o);o+=f.length}window.__all=all;
 window.__maps={};scene.traverse(c=>{if(c.isMesh&&c.material.map&&c.material.map.image)window.__maps[nameOf(c.material)]=c.material.map.image});
 return{list,mats,inst,trees:window.__trees,shrubs:window.__shrubs,art:window.__art,route:window.__route,over:{wide:window.__over(1100,590),phone:window.__over(358,480),phone2:window.__over(358,520)},maps:Object.keys(window.__maps),floats:at}});
fs.writeFileSync(D+'world.json',JSON.stringify(head));
const N=head.floats;const step=1<<20;const fd=fs.openSync(D+'world.bin','w');
for(let i=0;i<N;i+=step){const s=await p.evaluate(([i,j])=>{const u=new Uint8Array(window.__all.buffer,i*4,(j-i)*4);let s='';for(let k=0;k<u.length;k+=32768)s+=String.fromCharCode(...u.subarray(k,k+32768));return btoa(s)},[i,Math.min(N,i+step)]);fs.writeSync(fd,Buffer.from(s,'base64'))}fs.closeSync(fd);
for(const k of head.maps){const u=await p.evaluate(k=>window.__maps[k].toDataURL?window.__maps[k].toDataURL('image/png'):'',k);if(u)fs.writeFileSync(D+'tex/'+k+'.png',Buffer.from(u.split(',')[1],'base64'))}
console.log('floats',N,'materials',Object.keys(head.mats).length,'groups',head.list.length,'instanced',head.inst.map(i=>i.name+'x'+i.count).join(' '));
await b.close()})().catch(e=>{console.log('FAIL',e.message.slice(0,500));process.exit(1)})

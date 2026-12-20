import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const $ = s=>document.querySelector(s);
const renderMode = location.search.includes('render');
if(renderMode) document.body.classList.add('render');
const canvas=$('canvas'), renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,preserveDrawingBuffer:renderMode});
renderer.setPixelRatio(Math.min(2,devicePixelRatio));
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
const scene=new T.Scene(), camera=new T.OrthographicCamera(-1,1,1,-1,.1,1200);
const controls=new OrbitControls(camera,canvas);
controls.enablePan=false;
controls.minZoom=.42;
controls.maxZoom=4;
controls.maxPolarAngle=Math.PI;
const pmrem=new T.PMREMGenerator(renderer);
scene.environment=pmrem.fromScene(new RoomEnvironment(),.04).texture;
scene.environmentIntensity=.68;
const sun=new T.DirectionalLight(0xfff7f0,2.1);
sun.position.set(-65,125,-56);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-120,right:120,top:120,bottom:-120,near:1,far:340});
sun.shadow.normalBias=.07;
sun.shadow.radius=4;
scene.add(sun);
const floor=new T.Mesh(new T.PlaneGeometry(700,700),new T.ShadowMaterial({opacity:.14}));
floor.rotation.x=-Math.PI/2;
floor.position.y=-1.35;
floor.receiveShadow=true;
scene.add(floor);
const query=new URLSearchParams(location.search);
let mode=query.has("open")?5:query.has("power")?4:0,model,parts=[],paint=0;
const colors=[
 ['Листва',0x327454,0x93d355],
 ['Мандарин',0xe85918,0xff963a],['Молоко',0xe4ded3,0xfffaf2],
 ['Мята',0x60b5ac,0x9be2bc],['Лаванда',0x9489d5,0xcac0f6],['Графит',0x27282b,0x46474c]
];
function draw(){
 floor.visible=camera.position.y>5;
 renderer.render(scene,camera);
}
function color(i){
 paint=i;
 [...$('.paints').children].forEach((el,j)=>el.setAttribute('aria-pressed',j===i));
 for(const m of parts){
  if(/^(Key|Plate|Shell)/.test(m.name)) m.material.color.setHex(colors[i][m.name.startsWith('Key')?2:1]);
 }
 draw();
}
colors.forEach(([label,base],i)=>{
 const btn=document.createElement('button');
 btn.title=label;btn.setAttribute('aria-label',label);
 btn.style.background='#'+base.toString(16).padStart(6,'0');
 btn.onclick=()=>color(i);
 $('.paints').append(btn);
});
function frame(){
 const w=canvas.parentElement.clientWidth,h=canvas.parentElement.clientHeight;
 const mobile=w<=760, ratio=w/h;
 const height=mode===2?Math.max(mobile?260:202,96/ratio):mode===4?Math.max(66,(mobile?72:94)/ratio):mode===3?Math.max(74,85/ratio):Math.max(mobile?115:94,(mobile?79:114)/ratio);
 const shift=mobile||renderMode?0:height*ratio*.06;
 Object.assign(camera,{left:-height*ratio/2-shift,right:height*ratio/2-shift,top:height*.5,bottom:-height*.5});
 camera.updateProjectionMatrix();
 renderer.setSize(w,h);
 draw();
}
function reset(){
 controls.target.set(0,mode===2?65:mode===1?10:mode===3?22:mode===5?25:19,0);
 camera.position.set(-69,mode===2?154:mode===1?275:290,196).add(controls.target);
 if(mode===5) camera.position.set(182,116,-238).add(controls.target);
 if(mode===1) camera.position.set(-54,365,87).add(controls.target);
 if(mode===4) camera.position.set(0,320,5).add(controls.target);
 if(mode===3) camera.position.set(-35,-310,100).add(controls.target);
 camera.zoom=1;
 controls.update();frame();
}
function setMode(i,refit=true){
 mode=i;
 const url=new URL(location.href);
 if(i===4) url.searchParams.set('power','1'); else url.searchParams.delete('power');
 if(i===5) url.searchParams.set('open','1'); else url.searchParams.delete('open');
 history.replaceState(null,'',url);
 [...$('.modes').children].forEach((el,j)=>el.setAttribute('aria-pressed',i===j));
 for(const m of parts){
  const upper=m.name.includes('Key')||/^(Plate|MX|Stem|Keeper)/.test(m.name);
  m.visible=i===4?/^(Shell|Pad|Wire|LiPo|Slider)/.test(m.name):i===3?upper:i!==1||!(upper||m.name==="Deck");
  const delta=m.name.includes('Key')?98:/^(MX|Stem)/.test(m.name)?62:({Plate:80,Keeper:49,Deck:35,Slider:19,Shell:0}[m.name]??19);
  m.position.copy(m.userData.rest);
  m.quaternion.copy(m.userData.orientation);
  if(i===2) m.position.y+=delta/1000;
  if(i===5 && upper){
   // CAD hinge line (y=-16, z=13.7) in the glTF frame, in metres.
   const pivot=new T.Vector3(0,.0137,.016);
   const tilt=new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0),24*Math.PI/180);
   m.position.sub(pivot).applyQuaternion(tilt).add(pivot);
   m.quaternion.premultiply(tilt);
  }
 }
 if(refit) reset(); else draw();
}
[...$('.modes').children].forEach((b,i)=>b.onclick=()=>setMode(i));
controls.addEventListener('change',draw);
canvas.ondblclick=reset;
window.onresize=frame;
reset();
const variants=new Map();
let requested=0;
function selectCaps(plain){
 const id=++requested;
 const path=plain?'tapich-plain.glb':'tapich.glb';
 const url=new URL(location.href);
 if(plain) url.searchParams.set('plain','1'); else url.searchParams.delete('plain');
 history.replaceState(null,'',url);
 [...$('.caps').children].forEach((el,i)=>el.setAttribute('aria-pressed',plain===(i===1)));
 $('#status').textContent='Загружаю модель…';
 $('#status').hidden=false;
 if(!variants.has(path))variants.set(path,new GLTFLoader().loadAsync(path));
 variants.get(path).then(gltf=>{
 if(id!==requested)return;
 if(model)scene.remove(model);
 model=gltf.scene;
 parts=[];
 model.scale.setScalar(1000);
 model.traverse(m=>{
  if(!m.isMesh)return;
  parts.push(m);
  if(m.userData.rest!==undefined)return;
  m.material=m.material.clone();
  // Approximate ambient occlusion on the recessed floors in local CAD units.
  if(!plain && m.name.startsWith('Key')){
   const pos=m.geometry.attributes.position;
   const shade=new Float32Array(pos.count*3).fill(1);
   m.geometry.computeBoundingBox();
   const floorZ=m.geometry.boundingBox.max.z-.64;
   for(let i=0;i<pos.count;i++){
    if(Math.abs(pos.getZ(i)-floorZ)<.001) shade.fill(.37,3*i,3*i+3);
   }
   m.geometry.setAttribute('color',new T.BufferAttribute(shade,3));
   m.material.vertexColors=true;
  }
  if(m.name==='LiPo') m.material.color.setHex(0x89949f);
  if(m.name==='WireMinus') m.material.color.setHex(0x090b0f);
  m.material.roughness=.54;
  m.material.metalness=/^(RF|USB|LiPo)/.test(m.name)?.55:0;
  m.castShadow=m.receiveShadow=true;
  m.userData.rest=m.position.clone();
  m.userData.orientation=m.quaternion.clone();
 });
 scene.add(model);
 const s=new T.Box3().setFromObject(model).getSize(new T.Vector3());
 $('#size').textContent=[s.x,s.z,s.y].map(n=>Number(n.toFixed(1))).join(' × ')+' мм';
 $('#status').hidden=true;
 color(paint);setMode(mode,false);
 }).catch(()=>{
  variants.delete(path);
  if(id===requested)$('#status').textContent='Ошибка загрузки '+path;
 });
}
[...$('.caps').children].forEach((el,i)=>el.onclick=()=>selectCaps(i===1));
selectCaps(new URLSearchParams(location.search).has('plain'));

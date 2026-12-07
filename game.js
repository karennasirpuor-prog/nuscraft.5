import * as THREE from 'three';
import { createCreatures, updateCreatures } from './ai.js';
import { createSurvival, saveWorld, loadWorld, ITEMS } from './survival.js';

const root=document.querySelector('#game'),loading=document.querySelector('#loading'),menu=document.querySelector('#menu'),help=document.querySelector('#help'),hud=document.querySelector('#hud');
const scene=new THREE.Scene();scene.background=new THREE.Color(0x9bc8dc);scene.fog=new THREE.Fog(0x9bc8dc,24,76);
const camera=new THREE.PerspectiveCamera(76,innerWidth/innerHeight,.1,120);camera.position.set(0,4,8);
const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setSize(innerWidth,innerHeight);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;root.appendChild(renderer.domElement);
scene.add(new THREE.HemisphereLight(0xdaf3ff,0x596044,2.0));
const sun=new THREE.DirectionalLight(0xfff0d2,3.2);sun.position.set(-18,30,16);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.camera.left=-28;sun.shadow.camera.right=28;sun.shadow.camera.top=28;sun.shadow.camera.bottom=-28;sun.shadow.bias=-.0003;scene.add(sun);
const mats={grass:new THREE.MeshStandardMaterial({color:0x68a94f,roughness:1}),dirt:new THREE.MeshStandardMaterial({color:0x8c6544,roughness:1}),stone:new THREE.MeshStandardMaterial({color:0x89949b,roughness:.92}),wood:new THREE.MeshStandardMaterial({color:0x95623b,roughness:1}),leaves:new THREE.MeshStandardMaterial({color:0x397d4a,roughness:1}),sand:new THREE.MeshStandardMaterial({color:0xd9c58b,roughness:1}),brick:new THREE.MeshStandardMaterial({color:0xa95f4c,roughness:.9})};
const blockGeo=new THREE.BoxGeometry(1,1,1),world=new Map(),decor=[];let gameReady=false;const edits=JSON.parse(localStorage.getItem('nuscraft-edits')||'{}');let saveTick=0;const key=(x,y,z)=>x+','+y+','+z;
function addBlock(x,y,z,type,save=true){const k=key(x,y,z);if(world.has(k))return;const m=new THREE.Mesh(blockGeo,mats[type]||mats.grass);m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;m.userData={x,y,z,type};scene.add(m);world.set(k,m);if(save)decor.push(m);if(gameReady)edits[k]=type;return m}
function removeBlock(mesh){if(!mesh)return;scene.remove(mesh);const k=key(mesh.userData.x,mesh.userData.y,mesh.userData.z);world.delete(k);if(gameReady)edits[k]=null}
function heightAt(x,z){return Math.floor(1.2*Math.sin(x*.19)*Math.cos(z*.16)+.8*Math.sin(z*.28+x*.12))}
for(let x=-19;x<=19;x++)for(let z=-19;z<=19;z++){const h=heightAt(x,z);for(let y=-3;y<=h;y++)addBlock(x,y,z,y===h?'grass':y>h-3?'dirt':'stone');if(h<=0&&((x*13+z*7)%17===0))addBlock(x,h+1,z,'sand')}
function tree(x,z){const h=heightAt(x,z);for(let y=1;y<=4;y++)addBlock(x,h+y,z,'wood');for(let dx=-2;dx<=2;dx++)for(let dz=-2;dz<=2;dz++)for(let dy=2;dy<=5;dy++){if(Math.abs(dx)+Math.abs(dz)+(dy===5?1:0)<5&&Math.random()>.08)addBlock(x+dx,h+dy,z+dz,'leaves')}}
for(let i=0;i<34;i++){const x=Math.floor(Math.random()*35-17),z=Math.floor(Math.random()*35-17);if(Math.hypot(x,z)>6)tree(x,z)}
for(const [k,t] of Object.entries(edits)){const [x,y,z]=k.split(',').map(Number);const old=world.get(k);if(old)removeBlock(old);if(t)addBlock(x,y,z,t,false)}gameReady=true;
// distant mountain silhouettes
const mountainMat=new THREE.MeshStandardMaterial({color:0x718c91,roughness:1});
for(let i=0;i<18;i++){const a=i/18*Math.PI*2,r=37+Math.random()*7,h=8+Math.random()*10;const m=new THREE.Mesh(new THREE.ConeGeometry(5+Math.random()*3,h,5),mountainMat);m.position.set(Math.cos(a)*r,h/2-1,Math.sin(a)*r);m.receiveShadow=true;scene.add(m)}
// clouds
const cloudMat=new THREE.MeshStandardMaterial({color:0xffffff,roughness:1});for(let i=0;i<12;i++){const g=new THREE.Group(),cx=Math.random()*80-40,cz=Math.random()*80-40;for(let j=0;j<5;j++){const p=new THREE.Mesh(new THREE.BoxGeometry(2.8,1,2.2),cloudMat);p.position.set(j*1.5,Math.random()*.5,Math.random()*1.5);g.add(p)}g.position.set(cx,17+Math.random()*7,cz);scene.add(g)}
// water basin
const water=new THREE.Mesh(new THREE.PlaneGeometry(90,90),new THREE.MeshStandardMaterial({color:0x3c9fba,transparent:true,opacity:.66,roughness:.18,metalness:.08}));water.rotation.x=-Math.PI/2;water.position.y=-2.7;scene.add(water);
const player={pos:new THREE.Vector3(0,5,7),vel:new THREE.Vector3(),yaw:0,pitch:0,onGround:false};try{const p=JSON.parse(localStorage.getItem('nuscraft-player')||'null');if(p){player.pos.set(p.x,p.y,p.z);player.yaw=p.yaw||0;player.pitch=p.pitch||0}}catch{}camera.position.copy(player.pos);
const creatures=createCreatures(scene,heightAt);
const keys={};let locked=false,selected=0;const types=['grass','dirt','stone','wood','leaves','brick'],icons=['🟩','🟫','🪨','🪵','🌿','🧱'];const bar=document.querySelector('#hotbar');
types.forEach((t,i)=>{const s=document.createElement('div');s.className='slot'+(i===0?' active':'');s.innerHTML='<small>'+(i+1)+'</small>'+icons[i];s.onclick=()=>select(i);bar.appendChild(s)});
function select(i){selected=i;[...bar.children].forEach((e,n)=>e.classList.toggle('active',n===i))}

const ray=new THREE.Raycaster();ray.far=7;let target=null;
let survival;
function saveSlot(slot,state){return saveWorld(slot,{survival:{...state,inv:{...state.inv}},edits:{...edits},player:{x:player.pos.x,y:player.pos.y,z:player.pos.z,yaw:player.yaw,pitch:player.pitch}})}
async function loadSlot(slot){const d=await loadWorld(slot);if(!d)return null;for(const [k,t] of Object.entries(d.edits||{})){const [x,y,z]=k.split(',').map(Number);const old=world.get(k);if(old)removeBlock(old);if(t)addBlock(x,y,z,t,false);edits[k]=t}if(d.player){player.pos.set(d.player.x,d.player.y,d.player.z);player.yaw=d.player.yaw||0;player.pitch=d.player.pitch||0}return d.survival||null}
function breakTarget(hit){const mesh=hit.object,type=mesh.userData.type,k=key(mesh.userData.x,mesh.userData.y,mesh.userData.z),speed=survival?.miningSpeed(type)||1;setTimeout(()=>{if(world.get(k)!==mesh)return;removeBlock(mesh);if(survival)survival.give(type==='grass'?'dirt':type,1);notify('بلوک شکسته شد')},Math.max(65,650/speed))}
function placeTarget(hit,item){const block=['grass','dirt','stone','wood','leaves','brick','sand'].includes(item)?item:null;if(!block)return notify('این وسیله برای ساخت بلوک نیست');const n=hit.face.normal,p=hit.object.position.clone().add(n),x=Math.round(p.x),y=Math.round(p.y),z=Math.round(p.z);if(Math.abs(x-player.pos.x)<=1&&Math.abs(z-player.pos.z)<=1&&Math.abs(y-player.pos.y)<=2)return;if(survival?.state.inv[item]>0){addBlock(x,y,z,block);survival.state.inv[item]--;survival.render();notify('بلوک قرار گرفت')}}
survival=createSurvival({getTarget:()=>{aim();return target},breakBlock:breakTarget,placeBlock:placeTarget,save:saveSlot,load:loadSlot,keys});

function aim(){ray.setFromCamera(new THREE.Vector2(0,0),camera);const hits=ray.intersectObjects([...world.values()],false);target=hits[0]||null}
function notify(t){const el=document.querySelector('#toast');el.textContent=t;el.classList.add('show');clearTimeout(notify.timer);notify.timer=setTimeout(()=>el.classList.remove('show'),1400)}
renderer.domElement.addEventListener('click',()=>{if(!locked&&hud.classList.contains('hidden')===false)renderer.domElement.requestPointerLock()});
document.addEventListener('pointerlockchange',()=>{locked=document.pointerLockElement===renderer.domElement;document.querySelector('#hint').style.display=locked?'none':'block'});
document.addEventListener('mousemove',e=>{if(!locked)return;player.yaw-=e.movementX*.0022;player.pitch-=e.movementY*.0022;player.pitch=Math.max(-1.48,Math.min(1.48,player.pitch));camera.rotation.set(player.pitch,player.yaw,0,'YXZ')});
document.addEventListener('keydown',e=>{keys[e.code]=true;if(/^Digit[1-6]$/.test(e.code))select(Number(e.code.slice(5))-1);if(e.code==='Space'&&player.onGround){player.vel.y=8.5;player.onGround=false}});
document.addEventListener('keyup',e=>keys[e.code]=false);
document.addEventListener('mousedown',e=>{if(!locked)return;aim();if(e.button===0&&target){breakTarget(target)}if(e.button===2&&target){placeTarget(target,survival?.state.selected||types[selected])}});
document.addEventListener('contextmenu',e=>e.preventDefault());
document.querySelector('#play').onclick=()=>{menu.classList.add('hidden');hud.classList.remove('hidden');renderer.domElement.requestPointerLock();notify('به دنیای NusCraft خوش آمدی!')};
document.querySelector('#how').onclick=()=>{menu.classList.add('hidden');help.classList.remove('hidden')};document.querySelector('#back').onclick=()=>{help.classList.add('hidden');menu.classList.remove('hidden')};
document.addEventListener('keydown',e=>{if(e.code==='KeyC'){try{localStorage.setItem('nuscraft-edits',JSON.stringify(edits));localStorage.setItem('nuscraft-player',JSON.stringify({x:player.pos.x,y:player.pos.y,z:player.pos.z,yaw:player.yaw,pitch:player.pitch}));notify('دنیای تو ذخیره شد')}catch{notify('ذخیره‌سازی ناموفق بود')}}if(e.code==='Escape'&&locked){document.exitPointerLock();menu.classList.remove('hidden');hud.classList.add('hidden')}});
function solidAt(x,y,z){return world.has(key(Math.round(x),Math.round(y),Math.round(z)))}
function update(dt){const forward=new THREE.Vector3(-Math.sin(player.yaw),0,-Math.cos(player.yaw)),right=new THREE.Vector3(Math.cos(player.yaw),0,-Math.sin(player.yaw));const move=new THREE.Vector3();if(keys.KeyW)move.add(forward);if(keys.KeyS)move.sub(forward);if(keys.KeyD)move.add(right);if(keys.KeyA)move.sub(right);if(move.lengthSq())move.normalize().multiplyScalar(locked?6.2:0);player.pos.addScaledVector(move,dt);
if(keys.Space&&player.onGround){player.vel.y=8.5;player.onGround=false;keys.Space=false}player.vel.y-=22*dt;player.pos.y+=player.vel.y*dt;player.onGround=false;
const feet=player.pos.y-1.65;for(let x=Math.floor(player.pos.x-.28);x<=Math.floor(player.pos.x+.28);x++)for(let z=Math.floor(player.pos.z-.28);z<=Math.floor(player.pos.z+.28);z++){const y=Math.floor(feet-.02);if(solidAt(x,y,z)&&player.vel.y<=0){player.pos.y=y+2.66;player.vel.y=0;player.onGround=true}}
if(player.pos.y< -12){player.pos.set(0,8,7);player.vel.set(0,0,0);notify('دوباره به خشکی برگشتی!')}
camera.position.copy(player.pos);updateCreatures(creatures,player.pos,dt);survival?.tick(dt);saveTick+=dt;if(saveTick>=3){saveTick=0;try{localStorage.setItem('nuscraft-edits',JSON.stringify(edits));localStorage.setItem('nuscraft-player',JSON.stringify({x:player.pos.x,y:player.pos.y,z:player.pos.z,yaw:player.yaw,pitch:player.pitch}))}catch{notify('فضای ذخیره‌سازی پر شده است')}}document.querySelector('#coords').textContent=Math.round(player.pos.x)+', '+Math.round(player.pos.z);aim()}
let prev=performance.now();function animate(now){requestAnimationFrame(animate);const dt=Math.min((now-prev)/1000,.04);prev=now;update(dt);renderer.render(scene,camera)}requestAnimationFrame(animate);
addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight)});
setTimeout(()=>{loading.style.opacity='0';setTimeout(()=>loading.remove(),550)},900);

import * as THREE from 'three';
import { createCreatures, updateCreatures } from './ai.js';
import { createSurvival, saveWorld, loadWorld, ITEMS } from './survival.js';
import { VoxelWorld, WORLD, terrainHeight } from './voxel-world.js';
import { sound, startMusic, toggleAudio } from './audio.js';
import { LanPeer } from './netplay.js';

const root=document.querySelector('#game'),loading=document.querySelector('#loading'),menu=document.querySelector('#menu'),help=document.querySelector('#help'),hud=document.querySelector('#hud');
const scene=new THREE.Scene();scene.background=new THREE.Color(0x9bc8dc);scene.fog=new THREE.Fog(0x9bc8dc,24,76);
const camera=new THREE.PerspectiveCamera(76,innerWidth/innerHeight,.1,120);camera.position.set(0,4,8);
const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setSize(innerWidth,innerHeight);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;root.appendChild(renderer.domElement);
scene.add(new THREE.HemisphereLight(0xdaf3ff,0x596044,2.0));
const sun=new THREE.DirectionalLight(0xfff0d2,3.2);sun.position.set(-18,30,16);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.camera.left=-28;sun.shadow.camera.right=28;sun.shadow.camera.top=28;sun.shadow.camera.bottom=-28;sun.shadow.bias=-.0003;scene.add(sun);
const edits=JSON.parse(localStorage.getItem('nuscraft-edits')||'{}');let saveTick=0;
const voxel=new VoxelWorld(scene,edits),world=voxel.solid;voxel.updateAround(0,0);
function addBlock(x,y,z,type){voxel.setBlock(x,y,z,type)}
function removeBlock(mesh){const b=mesh?.userData?.blocks?.[mesh.userData._lastHit];if(b)voxel.removeBlock(b.x,b.y,b.z)}
function heightAt(x,z){return terrainHeight(x,z)}
// distant mountain silhouettes
const mountainMat=new THREE.MeshStandardMaterial({color:0x718c91,roughness:1});
for(let i=0;i<18;i++){const a=i/18*Math.PI*2,r=37+Math.random()*7,h=8+Math.random()*10;const m=new THREE.Mesh(new THREE.ConeGeometry(5+Math.random()*3,h,5),mountainMat);m.position.set(Math.cos(a)*r,h/2-1,Math.sin(a)*r);m.receiveShadow=true;scene.add(m)}
// clouds
const cloudMat=new THREE.MeshStandardMaterial({color:0xffffff,roughness:1});for(let i=0;i<12;i++){const g=new THREE.Group(),cx=Math.random()*80-40,cz=Math.random()*80-40;for(let j=0;j<5;j++){const p=new THREE.Mesh(new THREE.BoxGeometry(2.8,1,2.2),cloudMat);p.position.set(j*1.5,Math.random()*.5,Math.random()*1.5);g.add(p)}g.position.set(cx,17+Math.random()*7,cz);scene.add(g)}
// water basin
const water=new THREE.Mesh(new THREE.PlaneGeometry(300,300),new THREE.MeshStandardMaterial({color:0x3c9fba,transparent:true,opacity:.48,roughness:.18}));water.rotation.x=-Math.PI/2;water.position.y=9;scene.add(water);
const player={pos:new THREE.Vector3(0,terrainHeight(0,7)+3,7),vel:new THREE.Vector3(),yaw:0,pitch:0,onGround:false};try{const p=JSON.parse(localStorage.getItem('nuscraft-player')||'null');if(p){player.pos.set(p.x,p.y,p.z);player.yaw=p.yaw||0;player.pitch=p.pitch||0}}catch{}camera.position.copy(player.pos);
const creatures=createCreatures(scene,heightAt);
const keys={};let locked=false,selected=0;const types=['grass','dirt','stone','wood','leaves','brick'],icons=['🟩','🟫','🪨','🪵','🌿','🧱'];const bar=document.querySelector('#hotbar');
types.forEach((t,i)=>{const s=document.createElement('div');s.className='slot'+(i===0?' active':'');s.innerHTML='<small>'+(i+1)+'</small>'+icons[i];s.onclick=()=>select(i);bar.appendChild(s)});
function select(i){selected=i;if(survival)survival.state.selected=types[i];[...bar.children].forEach((e,n)=>e.classList.toggle('active',n===i))}

const ray=new THREE.Raycaster();ray.far=7;let target=null,targetBlock=null;
creatures.forEach(c=>c.group.traverse(o=>{o.userData.creature=c}));
let survival;
function saveSlot(slot,state){return saveWorld(slot,{survival:{...state,inv:{...state.inv}},edits:{...edits},player:{x:player.pos.x,y:player.pos.y,z:player.pos.z,yaw:player.yaw,pitch:player.pitch}})}
async function loadSlot(slot){const d=await loadWorld(slot);if(!d)return null;for(const [k,t] of Object.entries(d.edits||{})){const [x,y,z]=k.split(',').map(Number);edits[k]=t;voxel.setBlock(x,y,z,t)}if(d.player){player.pos.set(d.player.x,d.player.y,d.player.z);player.yaw=d.player.yaw||0;player.pitch=d.player.pitch||0}return d.survival||null}
function breakTarget(hit){const b=voxel.hitInfo(hit);if(!b||b.y===0)return;const type=b.type,k=b.x+','+b.y+','+b.z,speed=survival?.miningSpeed(type)||1;if(survival&&!survival.canMine(type)){notify('برای این سنگ کلنگ قوی‌تری لازم است');return}setTimeout(()=>{if(voxel.get(b.x,b.y,b.z)!==type)return;voxel.removeBlock(b.x,b.y,b.z);netPeer?.send({type:'block',x:b.x,y:b.y,z:b.z,remove:true});if(survival)survival.give(type==='grass'?'dirt':type,1);sound('break');notify('بلوک شکسته شد')},Math.max(65,650/speed))}
function placeTarget(hit,item){const block=['grass','dirt','stone','wood','leaves','brick','sand','furnace','torch'].includes(item)?item:null;if(!block)return notify('این وسیله برای ساخت بلوک نیست');const b=voxel.hitInfo(hit);if(!b)return;const n=hit.face.normal,x=b.x+Math.round(n.x),y=b.y+Math.round(n.y),z=b.z+Math.round(n.z);if(y<1||y>=WORLD.height||Math.abs(x-player.pos.x)<=1&&Math.abs(z-player.pos.z)<=1&&Math.abs(y-player.pos.y)<=2)return;if(survival?.state.inv[item]>0){addBlock(x,y,z,block);netPeer?.send({type:'block',x,y,z,block});survival.state.inv[item]--;survival.render();sound('place');notify('بلوک قرار گرفت')}}
survival=createSurvival({getTarget:()=>{aim();return target},breakBlock:breakTarget,placeBlock:placeTarget,save:saveSlot,load:loadSlot,keys,attack:attackCreature});
const remoteAvatar=new THREE.Mesh(new THREE.CapsuleGeometry(.42,1.05,4,8),new THREE.MeshStandardMaterial({color:0x55d9e8}));remoteAvatar.visible=false;scene.add(remoteAvatar);
let netPeer=null,netTick=0;
function netStatus(t){const e=document.querySelector('#net-status');if(e)e.textContent=t}
function handleNet(msg){if(msg.type==='player'){remoteAvatar.visible=true;remoteAvatar.position.set(msg.x,msg.y-0.8,msg.z);remoteAvatar.rotation.y=msg.yaw||0}if(msg.type==='block'){if(msg.remove)voxel.removeBlock(msg.x,msg.y,msg.z);else voxel.setBlock(msg.x,msg.y,msg.z,msg.block)}}
function createNetUI(){const panel=document.createElement('div');panel.id='net-panel';panel.className='survival-panel hidden';panel.innerHTML='<h3>چندنفره محلی (LAN)</h3><p>هر دو دستگاه باید روی یک شبکه محلی باشند. کدها را بین دو بازیکن کپی کنید.</p><button id="net-offer">ساخت کد میزبان</button><textarea id="net-code" rows="5" placeholder="کد اتصال را اینجا قرار بده"></textarea><button id="net-answer">ساخت پاسخ مهمان</button><button id="net-connect">اتصال میزبان با پاسخ</button><button id="net-close">بستن</button><p id="net-status">آفلاین</p>';document.body.append(panel);
 const button=document.createElement('button');button.textContent='👥 چندنفره LAN';button.style.cssText='position:fixed;left:12px;top:104px;z-index:7;width:auto;padding:7px 12px;font-size:12px';button.onclick=()=>panel.classList.toggle('hidden');document.body.append(button);
 const $=q=>panel.querySelector(q),copy=async t=>{const el=$('#net-code');el.value=t;try{await navigator.clipboard.writeText(t);netStatus('کد کپی شد؛ برای بازیکن دیگر بفرست')}catch{netStatus('کد آماده است؛ آن را دستی کپی کن')}};
 $('#net-offer').onclick=async()=>{try{netPeer=new LanPeer(handleNet,netStatus);await copy(await netPeer.offer());netStatus('کد میزبان را برای مهمان بفرست')}catch(e){netStatus('ساخت کد ناموفق بود')}};
 $('#net-answer').onclick=async()=>{try{netPeer=new LanPeer(handleNet,netStatus);const answer=await netPeer.answer($('#net-code').value.trim());await copy(answer);netStatus('پاسخ را برای میزبان بفرست')}catch(e){netStatus('کد میزبان معتبر نیست')}};
 $('#net-connect').onclick=async()=>{try{if(!netPeer)throw Error();await netPeer.connect($('#net-code').value.trim())}catch(e){netStatus('ابتدا کد میزبان بساز')}};
 $('#net-close').onclick=()=>{panel.classList.add('hidden');netPeer?.close();remoteAvatar.visible=false};
}
createNetUI();


function aim(){ray.setFromCamera(new THREE.Vector2(0,0),camera);const hits=ray.intersectObjects(voxel.meshes,false);target=hits[0]||null;targetBlock=voxel.hitInfo(target)}
function attackCreature(){const hit=ray.intersectObjects(creatures.flatMap(c=>c.group.children),true)[0];if(!hit)return;let node=hit.object;while(node&&!node.userData.creature)node=node.parent;if(!node)return;const c=node.userData.creature;c.health-=survival?.attackPower()||1;sound('hit');if(c.health<=0){scene.remove(c.group);const i=creatures.indexOf(c);if(i>=0)creatures.splice(i,1);survival?.give(c.timid?'leather':'coal_ore',1);survival?.give(c.timid?'cooked_meat':'coal_ore',1);notify('موجود شکست خورد')}else notify('ضربه زدی! سلامتی دشمن: '+c.health)}
function notify(t){const el=document.querySelector('#toast');el.textContent=t;el.classList.add('show');clearTimeout(notify.timer);notify.timer=setTimeout(()=>el.classList.remove('show'),1400)}
renderer.domElement.addEventListener('click',()=>{if(!locked&&hud.classList.contains('hidden')===false&&!matchMedia('(pointer:coarse)').matches)renderer.domElement.requestPointerLock()});
document.addEventListener('pointerlockchange',()=>{locked=document.pointerLockElement===renderer.domElement;document.querySelector('#hint').style.display=locked?'none':'block'});
document.addEventListener('mousemove',e=>{if(!locked)return;player.yaw-=e.movementX*.0022;player.pitch-=e.movementY*.0022;player.pitch=Math.max(-1.48,Math.min(1.48,player.pitch));camera.rotation.set(player.pitch,player.yaw,0,'YXZ')});
let touchLook=null;renderer.domElement.addEventListener('pointerdown',e=>{if(e.pointerType==='touch')touchLook={x:e.clientX,y:e.clientY,id:e.pointerId}});renderer.domElement.addEventListener('pointermove',e=>{if(!touchLook||e.pointerId!==touchLook.id)return;const dx=e.clientX-touchLook.x,dy=e.clientY-touchLook.y;touchLook={x:e.clientX,y:e.clientY,id:e.pointerId};player.yaw-=dx*.006;player.pitch=Math.max(-1.48,Math.min(1.48,player.pitch-dy*.006));camera.rotation.set(player.pitch,player.yaw,0,'YXZ')});renderer.domElement.addEventListener('pointerup',()=>touchLook=null);renderer.domElement.addEventListener('pointercancel',()=>touchLook=null);
document.addEventListener('keydown',e=>{keys[e.code]=true;if(/^Digit[1-6]$/.test(e.code))select(Number(e.code.slice(5))-1);if(e.code==='Space'&&player.onGround){player.vel.y=8.5;player.onGround=false}});
document.addEventListener('keyup',e=>keys[e.code]=false);
document.addEventListener('mousedown',e=>{if(!locked)return;aim();if(e.button===0&&target){breakTarget(target)}else if(e.button===0){attackCreature()}if(e.button===2&&target){placeTarget(target,survival?.state.selected||types[selected])}});
document.addEventListener('contextmenu',e=>e.preventDefault());
document.querySelector('#play').onclick=()=>{menu.classList.add('hidden');hud.classList.remove('hidden');if(!matchMedia('(pointer:coarse)').matches)renderer.domElement.requestPointerLock();startMusic();notify('به دنیای NusCraft خوش آمدی!')};
document.querySelector('#how').onclick=()=>{menu.classList.add('hidden');help.classList.remove('hidden')};document.querySelector('#back').onclick=()=>{help.classList.add('hidden');menu.classList.remove('hidden')};
document.addEventListener('keydown',e=>{if(e.code==='KeyC'){try{localStorage.setItem('nuscraft-edits',JSON.stringify(edits));localStorage.setItem('nuscraft-player',JSON.stringify({x:player.pos.x,y:player.pos.y,z:player.pos.z,yaw:player.yaw,pitch:player.pitch}));notify('دنیای تو ذخیره شد')}catch{notify('ذخیره‌سازی ناموفق بود')}}if(e.code==='Escape'&&locked){document.exitPointerLock();menu.classList.remove('hidden');hud.classList.add('hidden')}});
function solidAt(x,y,z){return world.has(Math.round(x)+','+Math.round(y)+','+Math.round(z))}
function update(dt){const forward=new THREE.Vector3(-Math.sin(player.yaw),0,-Math.cos(player.yaw)),right=new THREE.Vector3(Math.cos(player.yaw),0,-Math.sin(player.yaw));const move=new THREE.Vector3();if(keys.KeyW)move.add(forward);if(keys.KeyS)move.sub(forward);if(keys.KeyD)move.add(right);if(keys.KeyA)move.sub(right);if(move.lengthSq())move.normalize().multiplyScalar(locked||matchMedia('(pointer:coarse)').matches?6.2:0);player.pos.addScaledVector(move,dt);player.pos.x=Math.max(-WORLD.half+2,Math.min(WORLD.half-2,player.pos.x));player.pos.z=Math.max(-WORLD.half+2,Math.min(WORLD.half-2,player.pos.z));
if(keys.Space&&player.onGround){player.vel.y=8.5;player.onGround=false;keys.Space=false;sound('jump')}player.vel.y-=22*dt;player.pos.y+=player.vel.y*dt;player.onGround=false;
const feet=player.pos.y-1.65;for(let x=Math.floor(player.pos.x-.28);x<=Math.floor(player.pos.x+.28);x++)for(let z=Math.floor(player.pos.z-.28);z<=Math.floor(player.pos.z+.28);z++){const y=Math.floor(feet-.02);if(solidAt(x,y,z)&&player.vel.y<=0){player.pos.y=y+2.66;player.vel.y=0;player.onGround=true}}
if(player.pos.y< -2){player.pos.set(0,terrainHeight(0,7)+3,7);player.vel.set(0,0,0);notify('دوباره به خشکی برگشتی!')}
camera.position.copy(player.pos);voxel.updateAround(player.pos.x,player.pos.z);netTick+=dt;if(netTick>.1){netTick=0;netPeer?.send({type:'player',x:player.pos.x,y:player.pos.y,z:player.pos.z,yaw:player.yaw})}updateCreatures(creatures,player.pos,dt,heightAt);survival?.tick(dt);if(!player.hitCooldown){const attacker=creatures.find(c=>!c.timid&&c.health>0&&Math.hypot(c.group.position.x-player.pos.x,c.group.position.z-player.pos.z)<1.55);if(attacker){survival?.damage(2);player.hitCooldown=1;sound('hit');notify('دشمن به تو حمله کرد!')}}if(player.hitCooldown)player.hitCooldown=Math.max(0,player.hitCooldown-dt);if(survival?.state.health<=0){survival.state.health=20;survival.render();player.pos.set(0,terrainHeight(0,7)+3,7);notify('از نو زنده شدی')}saveTick+=dt;if(saveTick>=3){saveTick=0;try{localStorage.setItem('nuscraft-edits',JSON.stringify(edits));localStorage.setItem('nuscraft-player',JSON.stringify({x:player.pos.x,y:player.pos.y,z:player.pos.z,yaw:player.yaw,pitch:player.pitch}))}catch{notify('فضای ذخیره‌سازی پر شده است')}}document.querySelector('#coords').textContent=Math.round(player.pos.x)+', '+Math.round(player.pos.z);aim()}
let prev=performance.now();function animate(now){requestAnimationFrame(animate);const dt=Math.min((now-prev)/1000,.04);prev=now;update(dt);renderer.render(scene,camera)}requestAnimationFrame(animate);
addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight)});
const audioButton=document.createElement('button');audioButton.textContent='🔊 صدا';audioButton.style.cssText='position:fixed;left:12px;top:58px;z-index:6;width:auto;padding:7px 12px;font-size:12px';audioButton.onclick=()=>{const on=toggleAudio();audioButton.textContent=on?'🔊 صدا':'🔇 بی‌صدا';if(on)startMusic();};document.body.append(audioButton);
setTimeout(()=>{loading.style.opacity='0';setTimeout(()=>loading.remove(),550)},900);

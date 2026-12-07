import * as THREE from 'three';
import brain from './ai/brain.json';

const creatureMat=(color)=>new THREE.MeshStandardMaterial({color,roughness:.82});
const deerMat=creatureMat(0xb77b4d),deerLight=creatureMat(0xf0d4a0),slimeMat=creatureMat(0x55c98b),eyeMat=creatureMat(0x172b32);
const bodyGeo=new THREE.BoxGeometry(0.9,0.75,1.25),headGeo=new THREE.BoxGeometry(.62,.62,.62),legGeo=new THREE.BoxGeometry(.2,.55,.2),eyeGeo=new THREE.BoxGeometry(.12,.14,.08);
function makeCreature(scene,x,z,timid){
 const group=new THREE.Group(),body=new THREE.Mesh(bodyGeo,timid?deerMat:slimeMat);body.position.y=.85;body.castShadow=true;group.add(body);
 const head=new THREE.Mesh(headGeo,timid?deerLight:slimeMat);head.position.set(0,1.18,-.58);head.castShadow=true;group.add(head);
 for(const side of [-1,1]){const eye=new THREE.Mesh(eyeGeo,eyeMat);eye.position.set(side*.17,1.25,-.9);group.add(eye)}
 const legs=[];for(const sx of [-.28,.28])for(const sz of [-.38,.38]){const leg=new THREE.Mesh(legGeo,timid?deerMat:slimeMat);leg.position.set(sx,.28,sz);leg.castShadow=true;group.add(leg);legs.push(leg)}
 group.position.set(x,0,z);scene.add(group);
 return {group,legs,timid,health:timid?8:14,maxHealth:timid?8:14,phase:Math.random()*6.28,dir:new THREE.Vector3(Math.random()-.5,0,Math.random()-.5).normalize(),speed:timid?2.5:1.55};
}
export function createCreatures(scene,heightAt){
 const list=[];
 for(let i=0;i<5;i++){let x=Math.round(Math.random()*28-14),z=Math.round(Math.random()*28-14);if(Math.hypot(x,z)<7)x+=10;list.push(makeCreature(scene,x,z,true))}
 for(let i=0;i<4;i++){let x=Math.round(Math.random()*28-14),z=Math.round(Math.random()*28-14);if(Math.hypot(x,z)<7)z-=10;list.push(makeCreature(scene,x,z,false))}
 return list;
}
function brainFlee(distance,approaching,timid){
 const f=[1,Math.min(distance/14,1),approaching?1:0,timid?1:0];
 const score=brain.weights.reduce((s,w,i)=>s+w*f[i],0);
 return score>=brain.threshold;
}
export function updateCreatures(list,player,dt){
 for(const c of list){
  const dx=player.x-c.group.position.x,dz=player.z-c.group.position.z,d=Math.hypot(dx,dz);
  const flee=brainFlee(d,dx*c.dir.x+dz*c.dir.z<0,c.timid);
  if(d>22||d<.001){c.phase+=dt;c.dir.set(Math.sin(c.phase),0,Math.cos(c.phase)).normalize()}
  else if(flee){c.dir.set(-dx,0,-dz).normalize()}
  else if(!c.timid&&d<13){c.dir.set(dx,0,dz).normalize()}
  else {c.phase+=dt*(c.timid?1.1:.7);if(Math.random()<dt*.45)c.dir.set(Math.sin(c.phase),0,Math.cos(c.phase)).normalize()}
  const speed=c.speed*(flee?1.65:1);
  c.group.position.x+=c.dir.x*speed*dt;c.group.position.z+=c.dir.z*speed*dt;
  c.group.rotation.y=Math.atan2(c.dir.x,c.dir.z);
  const floor=Math.floor(1.2*Math.sin(c.group.position.x*.19)*Math.cos(c.group.position.z*.16)+.8*Math.sin(c.group.position.z*.28+c.group.position.x*.12));
  c.group.position.y=floor+.1+Math.abs(Math.sin(c.phase*5))*.07;
  c.legs.forEach((leg,i)=>leg.rotation.x=Math.sin(c.phase*7+(i%2)*Math.PI)*.45);
 }
}

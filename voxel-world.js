import * as THREE from 'three';
export const WORLD={size:1000000,half:500000,height:64,chunk:16,view:1};
const MAT={
 bedrock:new THREE.MeshStandardMaterial({color:0x252a30,roughness:1}),grass:new THREE.MeshStandardMaterial({color:0x68a94f,roughness:1}),
 dirt:new THREE.MeshStandardMaterial({color:0x8c6544,roughness:1}),stone:new THREE.MeshStandardMaterial({color:0x89949b,roughness:.95}),
 wood:new THREE.MeshStandardMaterial({color:0x95623b}),leaves:new THREE.MeshStandardMaterial({color:0x397d4a}),
 sand:new THREE.MeshStandardMaterial({color:0xd9c58b}),coal_ore:new THREE.MeshStandardMaterial({color:0x41494f}),
 iron_ore:new THREE.MeshStandardMaterial({color:0xb18a70}),gold_ore:new THREE.MeshStandardMaterial({color:0xe4b84c}),
 diamond_ore:new THREE.MeshStandardMaterial({color:0x47d7d1}),brick:new THREE.MeshStandardMaterial({color:0xa95f4c}),furnace:new THREE.MeshStandardMaterial({color:0x42494e,roughness:1}),torch:new THREE.MeshStandardMaterial({color:0xffa52f,emissive:0x8c3d08,emissiveIntensity:.8})
};
const GEO=new THREE.BoxGeometry(1,1,1),DUMMY=new THREE.Object3D();
const key=(x,y,z)=>x+','+y+','+z;
function hash(x,y=0,z=0){let n=Math.imul(x|0,374761393)+Math.imul(y|0,668265263)+Math.imul(z|0,2147483647);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295}
function noise(x,z,scale){const a=Math.floor(x/scale),b=Math.floor(z/scale),u=x/scale-a,v=z/scale-b;const s=t=>t*t*(3-2*t);const q=(i,j)=>hash(i,0,j);return (q(a,b)*(1-s(u))+q(a+1,b)*s(u))*(1-s(v))+(q(a,b+1)*(1-s(u))+q(a+1,b+1)*s(u))*s(v)}
export function terrainHeight(x,z){return Math.max(8,Math.min(48,Math.floor(20+noise(x,z,180)*17+noise(x,z,47)*7)))}
export function terrainBlock(x,y,z){
 if(Math.abs(x)>=WORLD.half||Math.abs(z)>=WORLD.half||y<0||y>=WORLD.height)return null;
 if(y===0)return 'bedrock';
 const h=terrainHeight(x,z);if(y>h)return null;
 const caveA=noise(x+y*1.7,z-y*.9,21),caveB=noise(x-y*.8,z+y*1.3,13);
 if(y>2&&y<h-2&&caveA>.64&&caveB>.48)return null;
 if(y===h)return 'grass';if(y>=h-3)return 'dirt';
 const r=hash(x,y,z);
 if(y<18&&r>.997)return 'diamond_ore';
 if(y<28&&r>.991)return 'gold_ore';
 if(y<42&&r>.974)return 'iron_ore';
 if(r>.955)return 'coal_ore';
 return 'stone';
}
export class VoxelWorld{
 constructor(scene,edits={}){this.scene=scene;this.edits=edits;this.solid=new Map();this.chunks=new Map();this.meshes=[]}
 chunkKey(cx,cz){return cx+','+cz}
 chunkOf(x,z){return [Math.floor(x/WORLD.chunk),Math.floor(z/WORLD.chunk)]}
 generate(cx,cz){
  const ck=this.chunkKey(cx,cz);if(this.chunks.has(ck))return;
  const buckets=new Map(),blocks=[];
  for(let x=cx*WORLD.chunk;x<(cx+1)*WORLD.chunk;x++)for(let z=cz*WORLD.chunk;z<(cz+1)*WORLD.chunk;z++){
   const treeColumn=new Map();
   for(let bx=x-2;bx<=x+2;bx++)for(let bz=z-2;bz<=z+2;bz++){
    if(hash(bx,777,bz)<.994)continue;
    const base=terrainHeight(bx,bz),dx=x-bx,dz=z-bz;
    if(x===bx&&z===bz)for(let dy=1;dy<=4;dy++)treeColumn.set(base+dy,'wood');
    for(let dy=3;dy<=6;dy++)if(Math.abs(dx)+Math.abs(dz)+(dy===6?1:0)<5&&!treeColumn.has(base+dy))treeColumn.set(base+dy,'leaves');
   }
   for(let y=0;y<WORLD.height;y++){
    const k=key(x,y,z),edited=Object.prototype.hasOwnProperty.call(this.edits,k);
    let type=edited?this.edits[k]:terrainBlock(x,y,z);
    if(!edited&&!type)type=treeColumn.get(y)||null;
    if(!type)continue;this.solid.set(k,type);if(!buckets.has(type))buckets.set(type,[]);buckets.get(type).push({x,y,z,type});blocks.push(k);
   }
  }
  const meshes=[];
  for(const [type,list] of buckets){const mesh=new THREE.InstancedMesh(GEO,MAT[type]||MAT.stone,list.length);mesh.userData.blocks=list;mesh.userData.chunk=ck;mesh.castShadow=true;mesh.receiveShadow=true;
   list.forEach((b,i)=>{DUMMY.position.set(b.x,b.y,b.z);DUMMY.updateMatrix();mesh.setMatrixAt(i,DUMMY.matrix)});mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere();this.scene.add(mesh);meshes.push(mesh);this.meshes.push(mesh)}
  this.chunks.set(ck,{meshes,blocks});
 }
 rebuild(cx,cz){this.unload(cx,cz);this.generate(cx,cz)}
 unload(cx,cz){const ck=this.chunkKey(cx,cz),c=this.chunks.get(ck);if(!c)return;for(const m of c.meshes){this.scene.remove(m);const i=this.meshes.indexOf(m);if(i>=0)this.meshes.splice(i,1)}for(const k of c.blocks)this.solid.delete(k);this.chunks.delete(ck)}
 updateAround(x,z){const [cx,cz]=this.chunkOf(x,z),r=WORLD.view;for(let dx=-r;dx<=r;dx++)for(let dz=-r;dz<=r;dz++)this.generate(cx+dx,cz+dz);
  for(const [ck] of [...this.chunks]){const [a,b]=ck.split(',').map(Number);if(Math.abs(a-cx)>r||Math.abs(b-cz)>r)this.unload(a,b)}
 }
 setBlock(x,y,z,type){const k=key(x,y,z);this.edits[k]=type;const [cx,cz]=this.chunkOf(x,z);if(!this.chunks.has(this.chunkKey(cx,cz)))this.generate(cx,cz);else this.rebuild(cx,cz)}
 removeBlock(x,y,z){if(y===0)return false;const k=key(x,y,z);this.edits[k]=null;const [cx,cz]=this.chunkOf(x,z);if(this.chunks.has(this.chunkKey(cx,cz)))this.rebuild(cx,cz);return true}
 get(x,y,z){return this.solid.get(key(Math.round(x),Math.round(y),Math.round(z)))||null}
 hitInfo(hit){return hit?.object?.userData?.blocks?.[hit.instanceId]||null}
}

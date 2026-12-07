// NusCraft local survival systems: inventory, recipes, tools, survival stats, audio and world slots.
export const ITEMS = {
  grass:{name:'چمن',icon:'🟩',stack:64}, dirt:{name:'خاک',icon:'🟫',stack:64}, stone:{name:'سنگ',icon:'🪨',stack:64},
  wood:{name:'چوب',icon:'🪵',stack:64}, leaves:{name:'برگ',icon:'🌿',stack:64}, sand:{name:'شن',icon:'🏖️',stack:64},
  brick:{name:'آجر',icon:'🧱',stack:64}, planks:{name:'تخته چوب',icon:'🪚',stack:64}, stick:{name:'چوب‌دستی',icon:'🥢',stack:64},
  coal:{name:'زغال',icon:'⚫',stack:64}, iron_ore:{name:'سنگ آهن',icon:'⛏️',stack:64}, coal_ore:{name:'سنگ زغال',icon:'⚫',stack:64}, gold_ore:{name:'سنگ طلا',icon:'🟡',stack:64}, diamond_ore:{name:'الماس',icon:'💎',stack:64}, iron_ingot:{name:'شمش آهن',icon:'🔩',stack:64}, gold_ingot:{name:'شمش طلا',icon:'🪙',stack:64},
  wooden_pickaxe:{name:'کلنگ چوبی',icon:'⛏️',stack:1,tool:'pickaxe',speed:2,tier:1}, stone_pickaxe:{name:'کلنگ سنگی',icon:'⛏️',stack:1,tool:'pickaxe',speed:4,tier:2},
  iron_pickaxe:{name:'کلنگ آهنی',icon:'⛏️',stack:1,tool:'pickaxe',speed:6,tier:3}, gold_pickaxe:{name:'کلنگ طلایی',icon:'⛏️',stack:1,tool:'pickaxe',speed:7,tier:3}, diamond_pickaxe:{name:'کلنگ الماسی',icon:'💎',stack:1,tool:'pickaxe',speed:9,tier:4}, wooden_axe:{name:'تبر چوبی',icon:'🪓',stack:1,tool:'axe',speed:2},
  stone_axe:{name:'تبر سنگی',icon:'🪓',stack:1,tool:'axe',speed:4}, iron_axe:{name:'تبر آهنی',icon:'🪓',stack:1,tool:'axe',speed:6}, gold_axe:{name:'تبر طلایی',icon:'🪓',stack:1,tool:'axe',speed:7}, diamond_axe:{name:'تبر الماسی',icon:'💎',stack:1,tool:'axe',speed:9},
  wooden_sword:{name:'شمشیر چوبی',icon:'🗡️',stack:1,tool:'sword',damage:4}, stone_sword:{name:'شمشیر سنگی',icon:'🗡️',stack:1,tool:'sword',damage:6},
  iron_sword:{name:'شمشیر آهنی',icon:'⚔️',stack:1,tool:'sword',damage:8}, gold_sword:{name:'شمشیر طلایی',icon:'🗡️',stack:1,tool:'sword',damage:7}, diamond_sword:{name:'شمشیر الماسی',icon:'💎',stack:1,tool:'sword',damage:12}, bread:{name:'نان',icon:'🍞',stack:16,food:5}, apple:{name:'سیب',icon:'🍎',stack:16,food:4}, cooked_meat:{name:'گوشت پخته',icon:'🍖',stack:16,food:8}, leather:{name:'چرم',icon:'🟤',stack:64}, leather_helmet:{name:'کلاه چرمی',icon:'🪖',stack:1,armor:1,slot:'helmet'}, leather_chest:{name:'زره چرمی',icon:'🥋',stack:1,armor:3,slot:'chest'}, leather_legs:{name:'شلوار چرمی',icon:'👖',stack:1,armor:2,slot:'legs'}, leather_boots:{name:'چکمه چرمی',icon:'🥾',stack:1,armor:1,slot:'boots'}, iron_helmet:{name:'کلاه آهنی',icon:'⛑️',stack:1,armor:2,slot:'helmet'}, iron_chest:{name:'زره آهنی',icon:'🦺',stack:1,armor:6,slot:'chest'}, iron_legs:{name:'شلوار آهنی',icon:'🦿',stack:1,armor:5,slot:'legs'}, iron_boots:{name:'چکمه آهنی',icon:'🥾',stack:1,armor:2,slot:'boots'}, diamond_helmet:{name:'کلاه الماسی',icon:'💎',stack:1,armor:3,slot:'helmet'}, diamond_chest:{name:'زره الماسی',icon:'💎',stack:1,armor:8,slot:'chest'}, diamond_legs:{name:'شلوار الماسی',icon:'💎',stack:1,armor:6,slot:'legs'}, diamond_boots:{name:'چکمه الماسی',icon:'💎',stack:1,armor:3,slot:'boots'}, furnace:{name:'کوره',icon:'🔥',stack:16}, torch:{name:'مشعل',icon:'🕯️',stack:64}, raw_meat:{name:'گوشت خام',icon:'🥩',stack:16,food:2}
};
export const RECIPES = [
  {out:'planks',count:4,need:{wood:1},label:'۴ تخته از ۱ چوب'},
  {out:'stick',count:4,need:{planks:2},label:'۴ چوب‌دستی از ۲ تخته'},
  {out:'wooden_pickaxe',count:1,need:{planks:3,stick:2},label:'کلنگ چوبی'},
  {out:'wooden_axe',count:1,need:{planks:3,stick:2},label:'تبر چوبی'},
  {out:'wooden_sword',count:1,need:{planks:2,stick:1},label:'شمشیر چوبی'},
  {out:'stone_pickaxe',count:1,need:{stone:3,stick:2},label:'کلنگ سنگی'},
  {out:'stone_axe',count:1,need:{stone:3,stick:2},label:'تبر سنگی'},
  {out:'stone_sword',count:1,need:{stone:2,stick:1},label:'شمشیر سنگی'},
  {out:'iron_pickaxe',count:1,need:{iron_ingot:3,stick:2},label:'کلنگ آهنی'},
  {out:'iron_axe',count:1,need:{iron_ingot:3,stick:2},label:'تبر آهنی'},
  {out:'iron_sword',count:1,need:{iron_ingot:2,stick:1},label:'شمشیر آهنی'}, {out:'diamond_sword',count:1,need:{diamond_ore:2,stick:1},label:'شمشیر الماسی'}, {out:'leather_helmet',count:1,need:{leather:5},label:'کلاه چرمی'}, {out:'leather_chest',count:1,need:{leather:8},label:'زره چرمی'}, {out:'leather_legs',count:1,need:{leather:7},label:'شلوار چرمی'}, {out:'leather_boots',count:1,need:{leather:4},label:'چکمه چرمی'}, {out:'iron_helmet',count:1,need:{iron_ingot:5},label:'کلاه آهنی'}, {out:'iron_chest',count:1,need:{iron_ingot:8},label:'زره آهنی'}, {out:'iron_legs',count:1,need:{iron_ingot:7},label:'شلوار آهنی'}, {out:'iron_boots',count:1,need:{iron_ingot:4},label:'چکمه آهنی'},
  {out:'iron_ingot',count:1,need:{iron_ore:1,coal_ore:1},label:'ذوب آهن (نمونه)'}, {out:'gold_ingot',count:1,need:{gold_ore:1,coal_ore:1},label:'ذوب طلا (نمونه)'},
  {out:'furnace',count:1,need:{stone:8},label:'کوره'}, {out:'torch',count:4,need:{coal_ore:1,stick:1},label:'۴ مشعل'},
  {out:'gold_pickaxe',count:1,need:{gold_ingot:3,stick:2},label:'کلنگ طلایی'}, {out:'diamond_pickaxe',count:1,need:{diamond_ore:3,stick:2},label:'کلنگ الماسی'},
  {out:'gold_axe',count:1,need:{gold_ingot:3,stick:2},label:'تبر طلایی'}, {out:'diamond_axe',count:1,need:{diamond_ore:3,stick:2},label:'تبر الماسی'},
  {out:'gold_sword',count:1,need:{gold_ingot:2,stick:1},label:'شمشیر طلایی'},
  {out:'diamond_helmet',count:1,need:{diamond_ore:5},label:'کلاه الماسی'}, {out:'diamond_chest',count:1,need:{diamond_ore:8},label:'زره الماسی'}, {out:'diamond_legs',count:1,need:{diamond_ore:7},label:'شلوار الماسی'}, {out:'diamond_boots',count:1,need:{diamond_ore:4},label:'چکمه الماسی'}
];
const DB='nuscraft-worlds-v1';
function openDB(){return new Promise((resolve,reject)=>{const r=indexedDB.open(DB,1);r.onupgradeneeded=()=>r.result.createObjectStore('worlds');r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)})}
export async function saveWorld(slot,data){const db=await openDB();return new Promise((resolve,reject)=>{const tx=db.transaction('worlds','readwrite');tx.objectStore('worlds').put(data,slot);tx.oncomplete=()=>resolve(true);tx.onerror=()=>reject(tx.error)})}
export async function loadWorld(slot){const db=await openDB();return new Promise((resolve,reject)=>{const r=db.transaction('worlds').objectStore('worlds').get(slot);r.onsuccess=()=>resolve(r.result||null);r.onerror=()=>reject(r.error)})}
export function createSurvival({getTarget,breakBlock,placeBlock,save,load,keys,attack}){
 const inv=Object.fromEntries(Object.keys(ITEMS).map(k=>[k,0]));Object.assign(inv,{grass:12,dirt:8,wood:4});
 const state={inv,selected:'grass',health:20,hunger:20,armor:0,level:0,xp:0,tool:null,equipped:{}};
 const root=document.createElement('section');root.id='survival-ui';root.innerHTML=`
 <div class="survival-stats"><span id="health">❤️ 20/20</span><span id="hunger">🍗 20/20</span><span id="level">⭐ سطح ۰</span><button id="inv-toggle">Inventory / E</button></div>
 <div id="inventory-panel" class="survival-panel hidden"><h3>کوله‌پشتی و ساخت‌وساز</h3><div id="inventory-grid"></div><h4>دستور ساخت</h4><div id="recipes"></div><h4>تجهیزات و غذا</h4><div id="equipment"><button id="equip-item">پوشیدن زره انتخاب‌شده</button><button id="eat-item">خوردن غذای انتخاب‌شده</button><span id="armor-status">🛡️ زره: ۰</span></div><button id="close-inv">بستن</button></div>
 <div class="world-panel"><button id="save-world">ذخیره دنیا</button><button id="load-world">بارگذاری دنیا</button><select id="world-slot"><option value="world-1">جهان ۱</option><option value="world-2">جهان ۲</option><option value="world-3">جهان ۳</option></select></div>
 <div id="touch-controls"><div class="touch-pad"><button data-key="KeyW">▲</button><div><button data-key="KeyA">◀</button><button data-key="KeyS">▼</button><button data-key="KeyD">▶</button></div></div><button id="touch-jump">پرش</button><button id="touch-break">کندن</button><button id="touch-place">گذاشتن</button><button id="touch-attack">حمله</button></div>`;
 document.body.append(root);
 const $=s=>root.querySelector(s);
 const panel=$('#inventory-panel');
 function render(){ $('#health').textContent='❤️ '+state.health+'/20';$('#hunger').textContent='🍗 '+state.hunger+'/20';$('#level').textContent='⭐ سطح '+state.level;
  $('#inventory-grid').innerHTML=Object.entries(state.inv).filter(([k,v])=>v>0).map(([k,v])=>'<button data-item="'+k+'">'+(ITEMS[k]?.icon||'📦')+' '+ITEMS[k].name+' ×'+v+'</button>').join('');
  $('#recipes').innerHTML=RECIPES.map((r,i)=>'<button data-recipe="'+i+'">'+ITEMS[r.out].icon+' '+r.label+'</button>').join('');$('#armor-status').textContent='🛡️ زره: '+state.armor;
 }
 function give(item,n=1){if(!Object.prototype.hasOwnProperty.call(state.inv,item))return;state.inv[item]+=n;render()}
 function spend(need){if(Object.entries(need).some(([k,n])=>state.inv[k]<n))return false;for(const [k,n] of Object.entries(need))state.inv[k]-=n;return true}
 $('#inv-toggle').onclick=()=>panel.classList.toggle('hidden');$('#close-inv').onclick=()=>panel.classList.add('hidden');
 $('#inventory-grid').onclick=e=>{const b=e.target.closest('[data-item]');if(!b)return;state.selected=b.dataset.item;notifyLocal('انتخاب شد: '+ITEMS[state.selected].name)};
 $('#recipes').onclick=e=>{const b=e.target.closest('[data-recipe]');if(!b)return;const r=RECIPES[+b.dataset.recipe];if(!spend(r.need)){notifyLocal('مواد اولیه کافی نیست');return}give(r.out,r.count);notifyLocal('ساخته شد: '+ITEMS[r.out].name)};$('#equip-item').onclick=()=>{const it=ITEMS[state.selected];if(!it?.armor){notifyLocal('یک تکه زره انتخاب کن');return}const old=state.equipped[it.slot];if(old)state.inv[old]=(state.inv[old]||0)+1;state.equipped[it.slot]=state.selected;state.inv[state.selected]--;state.armor=Object.values(state.equipped).reduce((n,k)=>n+(ITEMS[k]?.armor||0),0);render();notifyLocal('زره پوشیده شد')};$('#eat-item').onclick=()=>{const it=ITEMS[state.selected];if(!it?.food||state.inv[state.selected]<1){notifyLocal('غذای قابل خوردن انتخاب کن');return}state.inv[state.selected]--;state.hunger=Math.min(20,state.hunger+it.food);render();notifyLocal('غذا خوردی')};
 $('#save-world').onclick=async()=>{try{await save($('#world-slot').value,state);notifyLocal('جهان ذخیره شد')}catch{notifyLocal('ذخیره‌سازی در این مرورگر در دسترس نیست')}};
 $('#load-world').onclick=async()=>{try{const d=await load($('#world-slot').value);if(!d){notifyLocal('این خانه خالی است');return}Object.assign(state,d);render();notifyLocal('اطلاعات بقا بارگذاری شد')}catch{notifyLocal('بارگذاری ناموفق بود')}};
 function notifyLocal(t){let n=document.querySelector('#toast');if(n){n.textContent=t;n.classList.add('show');setTimeout(()=>n.classList.remove('show'),1300)}}
 root.addEventListener('pointerdown',e=>{const b=e.target.closest('[data-key]');if(b){e.preventDefault();keys[b.dataset.key]=true;b.setPointerCapture?.(e.pointerId)}});root.addEventListener('pointerup',e=>{const b=e.target.closest('[data-key]');if(b)keys[b.dataset.key]=false});root.addEventListener('pointercancel',e=>{const b=e.target.closest('[data-key]');if(b)keys[b.dataset.key]=false});
 $('#touch-jump').onclick=()=>{keys.Space=true;setTimeout(()=>keys.Space=false,120)};
 $('#touch-break').onclick=()=>{const t=getTarget();if(t)breakBlock(t)};
 $('#touch-place').onclick=()=>{const t=getTarget();if(t)placeBlock(t,state.selected)};$('#touch-attack').onclick=()=>attack?.();
 document.addEventListener('keydown',e=>{if(e.code==='KeyE'&&!e.repeat)panel.classList.toggle('hidden')});
 if(matchMedia('(pointer:coarse)').matches)$('#touch-controls').classList.add('visible');
 render();
 return {state,give,render,damage(n){state.health=Math.max(0,state.health-Math.max(0,n-state.armor*.04));render()},feed(n){state.hunger=Math.min(20,state.hunger+n);render()},tick(dt){this._clock=(this._clock||0)+dt;if(this._clock>=1){const before=Math.floor(state.hunger);state.hunger=Math.max(0,state.hunger-this._clock*.025);if(state.hunger===0)state.health=Math.max(0,state.health-this._clock*.12);this._clock=0;if(Math.floor(state.hunger)!==before)render()}},canMine(block){const it=ITEMS[state.selected];if(block==='stone')return it?.tool==='pickaxe'&&it.tier>=1;if(block==='coal_ore')return it?.tool==='pickaxe'&&it.tier>=1;if(block==='iron_ore')return it?.tool==='pickaxe'&&it.tier>=2;if(block==='gold_ore'||block==='diamond_ore')return it?.tool==='pickaxe'&&it.tier>=3;return true},miningSpeed(block){const it=ITEMS[state.selected];return it?.tool==='pickaxe'&&['stone','coal_ore','iron_ore','gold_ore','diamond_ore'].includes(block)?it.speed:it?.tool==='axe'&&['wood','leaves'].includes(block)?it.speed:1},attackPower(){return ITEMS[state.selected]?.tool==='sword'?ITEMS[state.selected].damage:1}};
}

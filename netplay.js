// Peer-to-peer LAN multiplayer. Exchange the generated SDP text between devices on the same local network.
export class LanPeer{
 constructor(onData=()=>{},onStatus=()=>{}){this.onData=onData;this.onStatus=onStatus;this.pc=null;this.channel=null}
 async waitIce(){if(this.pc.iceGatheringState==='complete')return;await new Promise(resolve=>{const done=()=>{if(this.pc.iceGatheringState==='complete'){this.pc.removeEventListener('icegatheringstatechange',done);resolve()}};this.pc.addEventListener('icegatheringstatechange',done);setTimeout(resolve,12000)})}
 attach(channel){this.channel=channel;channel.onopen=()=>this.onStatus('متصل به هم‌بازی');channel.onclose=()=>this.onStatus('ارتباط قطع شد');channel.onmessage=e=>{try{this.onData(JSON.parse(e.data))}catch{}}}
 create(){this.pc=new RTCPeerConnection({iceServers:[]});this.pc.ondatachannel=e=>this.attach(e.channel);this.attach(this.pc.createDataChannel('nuscraft',{ordered:true}));return this}
 async offer(){if(!this.pc)this.create();const d=await this.pc.createOffer();await this.pc.setLocalDescription(d);await this.waitIce();return JSON.stringify(this.pc.localDescription)}
 async answer(offer){if(!this.pc){this.pc=new RTCPeerConnection({iceServers:[]});this.pc.ondatachannel=e=>this.attach(e.channel)}await this.pc.setRemoteDescription(JSON.parse(offer));const d=await this.pc.createAnswer();await this.pc.setLocalDescription(d);await this.waitIce();return JSON.stringify(this.pc.localDescription)}
 async connect(answer){await this.pc.setRemoteDescription(JSON.parse(answer));this.onStatus('در حال اتصال...')}
 send(data){if(this.channel?.readyState==='open')this.channel.send(JSON.stringify(data))}
 close(){this.channel?.close();this.pc?.close();this.pc=null;this.channel=null;this.onStatus('آفلاین')}
}

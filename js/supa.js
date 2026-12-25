// Kenh choi chung qua Supabase Realtime (broadcast, khong can bang du lieu)
// Goi mien phi: 100 luot tin/giay cho ca du an, moi tin tinh 1 luot gui + 1 luot cho moi nguoi nhan.
// Vi vay nhip gui vi tri tu giam theo so nguoi: 2 nguoi ~10 lan/giay, 5 nguoi ~3 lan/giay; dung yen thi khong gui.
import {SUPABASE_URL as U,SUPABASE_KEY as K} from './cauhinh.js';
export const coSupa=()=>!!(U&&K);
const chu='abcdefghjkmnpqrstuvwxyz23456789';const ngau=n=>Array.from(crypto.getRandomValues(new Uint8Array(n)),x=>chu[x%chu.length]).join('');
export function maSanh(){const q=new URLSearchParams(location.search).get('sanh')||'';if(/^[a-z0-9]{4,12}$/.test(q))return q;const m=ngau(6);datSanh(m);return m}
export function datSanh(m){const u=new URL(location.href);u.searchParams.set('sanh',m);history.replaceState(null,'',u)}
let nap;const thuVien=()=>nap??=new Promise((r,j)=>{if(window.supabase)return r();const s=document.createElement('script');s.src='lib/supabase.js';s.onload=()=>r();s.onerror=()=>{nap=null;j(Error('lib'))};document.head.append(s)});
export async function moPhong(){await thuVien();const sb=window.supabase.createClient(U,K,{auth:{persistSession:false},realtime:{params:{eventsPerSecond:20}}});const id=ngau(12),sanh=maSanh();const me={},ban=new Map(),hs=[],hc=[];let kSanh,kPhong=null,cgP=null,noi=false,hen=0,cuoi=0,cuoiP='',cuoiK='',nhipS=0;
 const pk=(i,p,t)=>({peer:i,isMe:t,sameTab:t,presence:p});const bao=()=>{const l=[pk(id,{...me},true),...[...ban].map(([i,b])=>pk(i,b.d,false))];for(const h of hs)h({peers:l})};
 const nhan=(m,phong)=>{const i=m&&m.i;if(typeof i!='string'||i.length>20||i===id)return;if(m.x){if(ban.delete(i))bao();return}if(!m.d||typeof m.d!='object')return;if(ban.size>40&&!ban.has(i))return;const b=ban.get(i),t=performance.now();
  if(!phong&&b&&t-b.phong<6000){b.t=t;return}// da co ban day du tu kenh phong
  const moi=!b;ban.set(i,{d:m.d,t,phong:phong?t:(b?b.phong:-1e9)});if(moi||m.hi)setTimeout(()=>gui(true),60+Math.random()*240);bao()};
 const kenh=(ten,phong)=>new Promise((r,j)=>{const c=sb.channel(ten,{config:{broadcast:{self:false,ack:false}}});c.on('broadcast',{event:'s'},({payload})=>nhan(payload,phong));let x=false;c.subscribe((s,e)=>{if(s=='SUBSCRIBED'){c.ok=true;if(!phong){noi=true;hc.forEach(h=>h(true))}if(!x){x=true;r(c)}gui(true,true)}else{c.ok=false;if(!phong){noi=false;hc.forEach(h=>h(false))}if(!x&&(s=='CHANNEL_ERROR'||s=='TIMED_OUT')){x=true;j(e||Error(s))}}})});
 const day=(c,m)=>{if(c&&c.ok)c.send({type:'broadcast',event:'s',payload:m}).catch?.(()=>{})};
 function gui(het,hi){clearTimeout(hen);hen=0;cuoi=performance.now();const d={...me};cuoiP=JSON.stringify(d.p);const{p,den,...k}=d;const kk=JSON.stringify(k)+den;const doi=kk!==cuoiK;cuoiK=kk;
  if(me.bd&&kPhong){day(kPhong,{i:id,d,hi});if(het||performance.now()-nhipS>4000){nhipS=performance.now();day(kSanh,{i:id,d:{...d,pl:null},hi})}}else if(het||doi||performance.now()-nhipS>2500){nhipS=performance.now();day(kSanh,{i:id,d,hi})}}
 async function theoPhong(){const cg=me.bd&&Number.isInteger(me.cg)?me.cg:null;if(cg===cgP)return;cgP=cg;const cu=kPhong;kPhong=null;if(cu)sb.removeChannel(cu);if(cg!=null)try{const c=await kenh('nt-'+sanh+'-'+cg,true);if(cgP===cg)kPhong=c;else sb.removeChannel(c)}catch(e){cgP=null;setTimeout(theoPhong,2500)}}
 const nhip=()=>{const n=1+[...ban.values()].filter(b=>b.d.bd&&b.d.cg===me.cg).length;return Math.max(100,n*n*1000/72)};
 setInterval(()=>{const t=performance.now();let x=false;for(const[i,b]of ban)if(t-b.t>11000){ban.delete(i);x=true}if(x)bao();if(t-cuoi>2200&&Object.keys(me).length)gui()},700);
 addEventListener('pagehide',()=>{day(kSanh,{i:id,x:1});day(kPhong,{i:id,x:1})});
 kSanh=await kenh('nt-'+sanh,false);
 return{sanh,presence:async o=>{let quan=false;for(const k in o){if(o[k]===null)delete me[k];else me[k]=o[k];if(k!='p')quan=true}bao();theoPhong();if(quan){const{p,den,...k}=me;if(JSON.stringify(k)+den!==cuoiK){clearTimeout(hen);hen=setTimeout(()=>gui(true),30);return}}if(JSON.stringify(me.p)!==cuoiP&&!hen&&me.bd)hen=setTimeout(()=>gui(),Math.max(0,nhip()-(performance.now()-cuoi)))},onPeers:h=>{hs.push(h);setTimeout(bao,0);return()=>{}},onConnection:h=>{hc.push(h);h(noi);return()=>{}}}}

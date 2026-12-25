// Nha ga, duong ham, tau: hinh hoc va anh sang nuong tu Blender
import * as T from 'three';
import {layBin} from './kho.js';
import {tex} from './nv.js';
export const U={t:{value:0},A:{value:1},B:{value:0},C:{value:0},mA:{value:new T.Color(1,.86,.62)},mB:{value:new T.Color(1,.86,.62)},mC:{value:new T.Color(1,.05,.02)},ban:{value:.6},uot:{value:0},nen:{value:0},tau:{value:1},mT:{value:new T.Color(.92,.98,1)},nc:{value:0}};
const PI=Math.PI,E=4*PI;
let banT;const ban=()=>{if(!banT){banT=new T.TextureLoader().load('canh/ban.png');banT.wrapS=banT.wrapT=T.RepeatWrapping;banT.anisotropy=4}return banT};
export function napNen(ten,flip){const t=new T.TextureLoader().load('canh/'+ten+'.jpg');t.colorSpace=T.SRGBColorSpace;t.flipY=true;t.channel=1;t.anisotropy=4;return t}
let LA,LB,LC,LT;
const FRAG_MAPS=()=>T.ShaderChunk.lights_fragment_maps.replace('vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;','irradiance=vec3(0.);reflectedLight.directDiffuse*=uDD;vec3 lightMapIrradiance=vec3(0.);\n#ifdef GA\nlightMapIrradiance=lightMapTexel.rgb*uA*mA;if(uB>.002)lightMapIrradiance+=texture2D(tB,vLightMapUv).rgb*uB*mB;if(uC>.002)lightMapIrradiance+=texture2D(tC,vLightMapUv).rgb*uC*mC;lightMapIrradiance=lightMapIrradiance*lightMapIntensity+uNen*vec3(.55,.7,1.);\n#else\nlightMapIrradiance=(lightMapTexel.rgb*uTau*mT)*lightMapIntensity+uNen*vec3(.4,.5,.7);\n#endif\n').replace('iblIrradiance += getIBLIrradiance( geometryNormal );','');
export function vatLieu(ten,o={}){// ten: ten bo anh
 const m=new T.MeshStandardMaterial({roughness:1,metalness:o.kl||0,color:o.mau??0xffffff,side:o.haimat?T.DoubleSide:T.FrontSide});
 const s=o.s||1;if(ten){const c=tex('canh/'+ten+'_c.jpg',1,1),h=tex('canh/'+ten+'_h.jpg',0,1);m.map=c;m.roughnessMap=h;m.bumpMap=h;m.bumpScale=o.bump??2}else m.roughness=o.r??.6;
 if(o.lm){m.lightMap=o.lm=='ga'?LA:LT;m.lightMapIntensity=o.lm=='ga'?PI*4.2:E;if(o.lm=='ga')m.defines={...m.defines,GA:1}}
 m.envMapIntensity=o.env??.5;m.userData.s=s;
 m.onBeforeCompile=q=>{Object.assign(q.uniforms,{uA:U.A,uB:U.B,uC:U.C,mA:U.mA,mB:U.mB,mC:U.mC,uTau:U.tau,mT:U.mT,uNen:U.nen,tB:{value:LB},tC:{value:LC},tBan:{value:ban()},uBan:U.ban,uUot:U.uot,uT:U.t,uDD:{value:o.dd??0},uS:{value:s},uK:{value:o.ban??1}});
  q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;varying vec3 vWn;uniform float uS;').replace('#include <uv_vertex>',`#include <uv_vertex>
#ifdef USE_MAP
 vMapUv=uv*uS;
#endif
#ifdef USE_ROUGHNESSMAP
 vRoughnessMapUv=uv*uS;
#endif
#ifdef USE_BUMPMAP
 vBumpMapUv=uv*uS;
#endif`).replace('#include <begin_vertex>',`#include <begin_vertex>
 {vec4 wp=vec4(transformed,1.);
 #ifdef USE_INSTANCING
 wp=instanceMatrix*wp;
 #endif
 vWp=${o.lm=='ga'||o.tg?'(modelMatrix*wp).xyz':'wp.xyz'};vWn=normal;}`);
  q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWp;varying vec3 vWn;uniform float uA,uB,uC,uTau,uNen,uBan,uUot,uT,uDD,uK;uniform vec3 mA,mB,mC,mT;uniform sampler2D tB,tC,tBan;float gBan=0.,gUot=0.;')
  .replace('#include <map_fragment>',`#include <map_fragment>
 {vec3 n=abs(vWn);vec2 p=n.y>.6?vWp.xz:(n.x>.6?vWp.zy:vWp.xy);float a=texture2D(tBan,p*.071).r,b=texture2D(tBan,p*.23+.37).b;float g=smoothstep(.46,.78,a*.62+b*.45);
 #ifndef NHE
 if(n.y<.5){float d=texture2D(tBan,vec2(p.x*.31,p.y*.05)).g,d2=texture2D(tBan,vec2(p.x*.93+.4,p.y*.09)).g;g=max(g,smoothstep(.56,.80,d*.7+d2*.36)*.9);g=max(g,smoothstep(.45,-.05,p.y)*(.35+.6*b));}
 #endif
 gBan=clamp(g*uBan*uK,0.,1.);diffuseColor.rgb*=mix(vec3(1.),vec3(.23,.17,.115),gBan);
 #ifdef SAN
 gUot=smoothstep(.62-.30*uUot,.68-.30*uUot,texture2D(tBan,vWp.xz*.043+.21).r*.75+texture2D(tBan,vWp.xz*.17).b*.25+.06)*step(.01,uUot);diffuseColor.rgb*=1.-.45*gUot;
 #endif
 }`)
  .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+gBan*.25,.05,1.);roughnessFactor=mix(roughnessFactor,.045,gUot);')
  .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=normalize(mix(normal,nonPerturbedNormal,gUot*.96));')
  .replace('#if ( NUM_SPOT_LIGHTS','#if ( NUM_SPOT_LIGHTS');
  const beg=T.ShaderChunk.lights_fragment_begin,cut=beg.indexOf('#if ( NUM_SPOT_LIGHTS > 0 )');
  q.fragmentShader=q.fragmentShader.replace('#include <lights_fragment_begin>',(o.lm&&!o.dd?beg.slice(0,cut).replace('NUM_POINT_LIGHTS > 0 )','NUM_POINT_LIGHTS > 0 ) && !defined( NHE )'):beg.slice(0,cut))+(o.lm?'reflectedLight.directDiffuse*=uDD;\n':'')+beg.slice(cut)).replace('#include <lights_fragment_maps>',o.lm?FRAG_MAPS().replace('reflectedLight.directDiffuse*=uDD;',''):'#include <lights_fragment_maps>')};
 if(o.san)m.defines={...m.defines,SAN:1};
 m.customProgramCacheKey=()=>[o.lm,o.san,o.tg,ten?1:0].join();return m}
export async function napTinh(ten){const b=await layBin(ten);const hl=new Uint32Array(b,0,1)[0],H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,hl)));const base=4+hl,al=x=>x+(4-x%4)%4;H.g={};
 for(const L of H.luoi){let o=base+L.o;const n=L.n,g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(b,o,n*3),3));o+=n*12;const N=new Int8Array(b,o,n*4);g.setAttribute('normal',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(N,4),3,0,true));o+=n*4;g.setAttribute('uv',new T.BufferAttribute(new Float32Array(b,o,n*2),2));o+=n*8;g.setAttribute('uv1',new T.BufferAttribute(new Uint16Array(b,o,n*2),2,true));o+=n*4;g.setIndex(new T.BufferAttribute(L.b?new Uint32Array(b,o,L.i):new Uint16Array(b,o,L.i),1));g.computeBoundingSphere();H.g[L.m]=g}return H}
// ---- chu, bien, quang cao
export function bangChu(w,h,ve){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');ve(g,w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.ve=f=>{f(g,w,h);t.needsUpdate=true};return t}
function cu(g,w,h,k=1){for(let i=0;i<900*k;i++){g.fillStyle=`rgba(${20+Math.random()*40|0},${15+Math.random()*25|0},10,${Math.random()*.16})`;const r=Math.random()**3*w*.05;g.beginPath();g.ellipse(Math.random()*w,Math.random()*h,r,r*(.4+Math.random()),Math.random()*3,0,7);g.fill()}for(let i=0;i<14*k;i++){const x=Math.random()*w,q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,'rgba(40,25,10,.35)');q.addColorStop(1,'rgba(40,25,10,0)');g.fillStyle=q;g.fillRect(x,0,2+Math.random()*14,h*(.3+.7*Math.random()))}}
function xe(g,w,h,n=4){g.fillStyle='#6a655c';for(let i=0;i<n;i++){let x=Math.random()*w,y=Math.random()>.5?0:h;g.beginPath();g.moveTo(x,y);for(let k=0;k<9;k++)g.lineTo(x+(Math.random()-.2)*w*.4,y+(y?-1:1)*Math.random()*h*.22);g.closePath();g.fill()}}
export const qc=t=>tex('canh/'+t+'.jpg',1);
export function chuDen(s,mau='#ff5a1f',nen='#0a0503',w=1024,h=160){return bangChu(w,h,g=>veLed(g,w,h,s,mau,nen))}
export function veLed(g,w,h,s,mau='#ff5a1f',nen='#0a0503'){g.fillStyle=nen;g.fillRect(0,0,w,h);g.fillStyle=mau;let f=h*.86;g.font=`${f}px LED,monospace`;while(g.measureText(s).width>w*.92)g.font=`${f-=3}px LED,monospace`;g.textAlign='center';g.textBaseline='middle';g.fillText(s,w/2,h*.54);g.fillStyle='rgba(0,0,0,.55)';for(let x=0;x<w;x+=6)g.fillRect(x,0,2,h);for(let y=0;y<h;y+=6)g.fillRect(0,y,w,2)}
export function veTen(g,w,h,s){g.fillStyle='#12302b';g.fillRect(0,0,w,h);g.fillStyle='#cfc7ad';g.fillRect(0,0,w,7);g.fillRect(0,h-7,w,7);let f=h*.66;g.font=`600 ${f}px BC,sans-serif`;while(g.measureText(s).width>w*.86)g.font=`600 ${f-=3}px BC,sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(s,w/2,h*.53);cu(g,w,h,.35)}
// ---- dung
export async function dungGa(){LA=napNen('lm_a');LB=napNen('lm_b');LC=napNen('lm_c');LT=napNen('lm_t');const H=await napTinh('ga');const G=new T.Group(),P={};const g_='ga';
 const M={san:vatLieu('san',{lm:g_,s:1/1.8,san:1,env:.9,bump:1.2}),vien:vatLieu('betong',{lm:g_,s:.5,san:1,mau:0xd8d4c8}),gach_noi:vatLieu('betong',{lm:g_,s:1,mau:0xf0a820,san:1,ban:.8}),betong:vatLieu('betong',{lm:g_,s:.33}),ray:vatLieu('thep',{lm:g_,s:1,kl:.7,mau:0xb0a090,env:1}),go:vatLieu('ri',{lm:g_,s:1,mau:0x9a8a80}),gachA:vatLieu('gachA',{lm:g_,s:1/1.2,env:.7}),gachB:vatLieu('gachB',{lm:g_,s:1,env:.7}),tran:vatLieu('betong',{lm:g_,s:.25,mau:0xf0ece0}),khung:vatLieu('ri',{lm:g_,s:1,mau:0x787878}),ong:vatLieu('ri',{lm:g_,s:1}),capden:vatLieu(null,{lm:g_,mau:0x0c0c0c,r:.55}),nhua:vatLieu('nhua',{lm:g_,s:1,mau:0x8a3a18}),loa:vatLieu('nhua',{lm:g_,s:2,mau:0xb8b8b0}),sonxanh:vatLieu('ri',{lm:g_,s:1,mau:0x5a9a78}),sonxam:vatLieu('ri',{lm:g_,s:.8,mau:0xaeb4b0}),cuathoat:vatLieu('ri',{lm:g_,s:.7,mau:0x88a090}),cuon:vatLieu('thep',{lm:g_,s:1,kl:.4}),khungden:vatLieu('nhua',{lm:g_,s:1,mau:0x909088}),bdien:vatLieu(null,{lm:g_,mau:0xc8a21c,r:.5})};
 const den=new T.MeshBasicMaterial({color:0xffffff}),do_=new T.MeshBasicMaterial({color:0x300000}),ten=bangChu(1024,130,(g,w,h)=>veTen(g,w,h,'')),loira=chuDen('LỐI RA','#4dff8a','#031208',512,136);
 for(const k in H.g){let m=M[k];if(k=='den')m=den;if(k=='dendo')m=do_;if(k=='tenga'){m=vatLieu(null,{lm:g_,r:.45});m.map=ten;m.emissive=new T.Color(1,1,1);m.emissiveMap=ten;m.emissiveIntensity=.30}if(k=='loira')m=new T.MeshBasicMaterial({map:loira,color:0x202020});if(k.startsWith('bia')||k.startsWith('to')){m=vatLieu(null,{lm:g_,r:.6,ban:.3});m.map=k[0]=='b'?qc('qc'+k.slice(3)):qc('qn'+k.slice(2))}
  if(!m)m=vatLieu('betong',{lm:g_});if(!M[k])M[k]=m;const e=new T.Mesh(H.g[k],m);e.name=k;e.matrixAutoUpdate=false;G.add(e);P[k]=e}
 return{G,P,M,H,ten,den,do_}}
export async function dungHam(){const H=await napTinh('ham'),G=new T.Group();const D=[];for(let i=0;i<40;i++){D.push(34.5+i*8);D.push(-34.5-8-i*8)}const M={betong2:vatLieu('betong',{s:.3,tg:1,mau:0xa8a49c}),go2:vatLieu('ri',{s:1,tg:1,mau:0x8a7a70}),ong2:vatLieu('ri',{s:1,tg:1}),khung2:vatLieu('ri',{s:1,tg:1}),den2:new T.MeshBasicMaterial({color:0x6a5428})};
 for(const k in H.g){const e=new T.InstancedMesh(H.g[k],M[k],D.length);const q=new T.Matrix4();D.forEach((x,i)=>e.setMatrixAt(i,q.makeTranslation(x,0,0)));e.frustumCulled=false;if(k!='den2'||1)G.add(e)}const L=[...G.children];return{G,M,dem:n=>{for(const e of L)e.count=n}}}
export async function dungTau(){const[H,C,Q]=await Promise.all(['toa','cua','dau'].map(napTinh));const G=new T.Group(),t_='tau';
 const kinh=new T.MeshPhysicalMaterial({color:0x0c1214,roughness:.12,transparent:true,opacity:.17,envMapIntensity:1.3,side:T.DoubleSide,depthWrite:false});const kinhNgoai=kinh;
 const M={i_san:vatLieu('santau',{lm:t_,s:.7,san:1,ban:1.2}),i_thanh:vatLieu('nhua',{lm:t_,s:.6}),i_tran:vatLieu('nhua',{lm:t_,s:.5,mau:0xf4f2ea,ban:.7}),i_ghe:vatLieu('da',{lm:t_,s:1.6,env:.8,ban:.9,mau:0xb0a898}),i_crom:vatLieu('thep',{lm:t_,s:2,kl:.75,env:1.8,ban:.4}),i_toi:vatLieu('ri',{lm:t_,s:1,mau:0x404040}),i_gioang:vatLieu(null,{lm:t_,mau:0x121212,r:.5}),i_son:vatLieu(null,{lm:t_,mau:0xa01810,r:.4}),i_day:vatLieu(null,{lm:t_,mau:0x2a2a28,r:.8,haimat:1}),i_quai:vatLieu(null,{lm:t_,mau:0xd8d2c0,r:.35}),i_luoi:vatLieu('ri',{lm:t_,s:1,mau:0x909090}),i_den:new T.MeshBasicMaterial({color:0xffffff}),
  o_thep:vatLieu('thep',{s:.6,kl:.4,env:1.2,ban:.8,mau:0xf2ead8}),o_mai:vatLieu('ri',{s:.5,mau:0x9a9a98}),o_gam:vatLieu('ri',{s:1,mau:0x505050}),kinh,
  c_thep:vatLieu('thep',{s:.8,kl:.55,env:1.1}),c_trong:vatLieu('nhua',{s:.8}),c_gioang:vatLieu(null,{mau:0x111111,r:.5}),c_kinh:kinh,
  d_thep:vatLieu('thep',{s:.6,kl:.4,env:1.2,ban:.8,mau:0xf2ead8}),d_mai:vatLieu('ri',{s:.5,mau:0x9a9a98}),d_gioang:vatLieu(null,{mau:0x0d0d0d,r:.5}),d_kinh:new T.MeshPhysicalMaterial({color:0x05080a,roughness:.1,transparent:true,opacity:.72,envMapIntensity:1.4}),d_son:vatLieu('ri',{s:.8,mau:0x7a1410}),d_gam:vatLieu('ri',{s:1,mau:0x404040}),d_crom:vatLieu('thep',{s:2,kl:.7}),d_den:new T.MeshBasicMaterial({color:0xfff0cc}),d_dendo:new T.MeshBasicMaterial({color:0x700806})};
 const led=chuDen('NEXT TRAIN','#ff3a18','#0a0202',1024,170);M.d_led=new T.MeshBasicMaterial({map:led});
 for(let i=0;i<4;i++){const m=vatLieu(null,{lm:t_,r:.55,ban:.3});m.map=qc('qt'+i);M['i_qc'+i]=m}
 const CL=18,cua=[],X=[-1,0,1].map(i=>i*(CL+.36)),q=new T.Matrix4();
 for(const k in H.g){const e=new T.InstancedMesh(H.g[k],M[k],3);X.forEach((x,i)=>e.setMatrixAt(i,q.makeTranslation(x,0,0)));e.name=k;e.frustumCulled=false;if(k=='kinh')e.renderOrder=5;G.add(e)}
 // 48 canh cua: gop 2 nhom (thuong / lat guong)
 const lat=g=>{const h=g.clone();const p=h.attributes.position.array.slice();for(let i=0;i<p.length;i+=3)p[i]*=-1;h.setAttribute('position',new T.BufferAttribute(p,3));const n=g.attributes.normal,N=new Float32Array(n.count*3);for(let i=0;i<n.count;i++){N[i*3]=-n.getX(i);N[i*3+1]=n.getY(i);N[i*3+2]=n.getZ(i)}h.setAttribute('normal',new T.BufferAttribute(N,3));const I=g.index.array.slice();for(let i=0;i<I.length;i+=3){const t=I[i];I[i]=I[i+1];I[i+1]=t}h.setIndex(new T.BufferAttribute(I,1));return h};
 for(const x of X)for(const s of[1,-1])for(const d of[-6.6,-2.2,2.2,6.6])for(const l of[1,-1])cua.push({x0:x+d,l,s,g:l*s>0?0:1});
 const nhom=[0,1].map(g=>{const ds=cua.filter(c=>c.g==g);return{ds,ms:Object.keys(C.g).map(k=>{const e=new T.InstancedMesh(g?lat(C.g[k]):C.g[k],M[k],ds.length);e.frustumCulled=false;if(k=='c_kinh')e.renderOrder=5;G.add(e);return e})}});
 const dau=[];for(const s of[1,-1]){const g=new T.Group();for(const k in Q.g){const e=new T.Mesh(Q.g[k],k=='d_led'?M.d_led:M[k]);if(k=='d_led'){e.geometry=e.geometry.clone();const p=e.geometry.attributes.position,uv=new Float32Array(p.count*2);let a=9,b=-9,c=9,d=-9;for(let i=0;i<p.count;i++){a=Math.min(a,p.getZ(i));b=Math.max(b,p.getZ(i));c=Math.min(c,p.getY(i));d=Math.max(d,p.getY(i))}for(let i=0;i<p.count;i++){uv[i*2]=1-(p.getZ(i)-a)/(b-a);uv[i*2+1]=(p.getY(i)-c)/(d-c)}e.geometry.setAttribute('uv',new T.BufferAttribute(uv,2))}if(k=='d_kinh')e.renderOrder=5;g.add(e)}g.position.x=s*(CL*1.5+.36);if(s<0)g.rotation.y=PI;G.add(g);dau.push(g)}
 let cuA=-1;const y0=new T.Matrix4(),y1=new T.Matrix4().makeRotationY(PI);const mo=k=>{if(k.a===cuA)return;cuA=k.a;for(const n of nhom)n.ds.forEach((u,i)=>{const v=(u.s>0?k.a:k.b)*.68;q.copy(u.s>0?y0:y1).setPosition(u.x0+u.l*v,0,u.s*1.42);for(const e of n.ms){e.setMatrixAt(i,q);if(i==0)e.instanceMatrix.needsUpdate=true}})};mo({a:0,b:0});
 return{G,M,H,mo,led,cua,dau,X,kinh}}

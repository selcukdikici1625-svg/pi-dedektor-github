#pragma once
#include <pgmspace.h>
const char APP_HTML[] PROGMEM = R"rawhtml(<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<title>PI Dedektör</title>
<style>
:root{--bg:#0f1418;--pn:#182027;--ln:#2a3640;--tx:#e6edf2;--mu:#8a9aa6;--ac:#f2b33d;--ok:#4cc38a;--er:#e5534b}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);font:15px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
header{display:flex;align-items:center;gap:8px;padding:10px 12px;border-bottom:1px solid var(--ln);position:sticky;top:0;background:var(--bg);z-index:5}
header h1{font-size:17px;margin:0;flex:1}
#conn{font-size:12px;padding:3px 8px;border-radius:10px;background:var(--pn);color:var(--mu)}
#conn.on{color:var(--ok)}
main{display:grid;gap:10px;padding:10px;max-width:1200px;margin:auto;grid-template-columns:1fr}
@media(min-width:900px){main{grid-template-columns:400px 1fr}#mapbox{grid-column:2;grid-row:1 / span 3}}
.pn{background:var(--pn);border:1px solid var(--ln);border-radius:10px;padding:12px}
.pn h2{font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--mu);margin:0 0 8px}
button,select,input{font:inherit;color:var(--tx);background:#22303a;border:1px solid var(--ln);border-radius:8px;padding:8px 10px}
button{cursor:pointer}button:active{transform:scale(.97)}
button.pri{background:var(--ac);color:#1a1300;border-color:var(--ac);font-weight:600}
button.on{background:var(--ok);color:#00170b;border-color:var(--ok)}
.row{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:6px 0}
.row>*{flex:1 1 auto}
#big{font-size:56px;font-weight:700;font-variant-numeric:tabular-nums;text-align:center;line-height:1}
#bar{height:16px;background:#0b1013;border-radius:8px;overflow:hidden;margin:8px 0}
#barf{height:100%;width:0;background:linear-gradient(90deg,var(--ok),var(--ac),var(--er));transition:width .05s}
.kv{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;font-size:13px}
.kv div{background:#121a20;border-radius:6px;padding:6px}
.kv b{display:block;font-size:15px}
canvas{width:100%;display:block;border-radius:8px;background:#0b1013;touch-action:none}
#spark{height:90px}
#map{height:420px}
@media(min-width:900px){#map{height:620px}}
.mu{color:var(--mu);font-size:12px}
table{width:100%;border-collapse:collapse;font-size:13px}td,th{padding:4px;border-bottom:1px solid var(--ln);text-align:left}
#legend{height:10px;border-radius:5px;background:linear-gradient(90deg,#1d4e89,#2bb3a3,#c9d64a,#f2b33d,#e5534b)}
</style>
</head>
<body>
<header><h1>PI Dedektör</h1><span id="conn">Bağlı değil</span></header>
<main>
<section class="pn">
  <h2>Bağlantı</h2>
  <div class="row">
    <button id="bWifi">Wi-Fi</button>
    <button id="bBle">Bluetooth</button>
    <button id="bSim">Simülasyon</button>
  </div>
  <div class="row"><input id="ip" value="http://192.168.4.1" aria-label="Cihaz adresi"></div>
  <div class="row mu"><label><input type="checkbox" id="usePh" checked> Cihazda GPS yoksa telefonun GPS'ini kullan</label></div>
  <p class="mu">Wi-Fi: telefonu/laptopu "PI-Dedektor" ağına bağlayın (şifre 12345678). Bluetooth: Android uygulaması, Windows programı veya Android Chrome.</p>
</section>

<section class="pn">
  <h2>Sinyal</h2>
  <div id="big">0</div>
  <div id="bar"><div id="barf"></div></div>
  <canvas id="spark" width="600" height="90"></canvas>
  <div class="kv" style="margin-top:8px">
    <div>Bobin<b id="vCoil">–</b></div>
    <div>Akü<b id="vBat">–</b></div>
    <div>GPS<b id="vGps">–</b></div>
    <div>Zemin k<b id="vGb">–</b></div>
    <div>Hassasiyet<b id="vSens">5</b></div>
    <div>Durum<b id="vSt">–</b></div>
  </div>
  <div class="row">
    <button id="bZero" class="pri">Sıfırla</button>
    <button id="bGb">Zemin dengesi</button>
    <button id="bSnd">Ses kapalı</button>
  </div>
  <div class="row">
    <label class="mu" for="sens">Hassasiyet</label>
    <input id="sens" type="range" min="1" max="10" value="5">
  </div>
  <div class="row">
    <label class="mu" for="coilSel">Bobin</label>
    <select id="coilSel"><option value="auto">Otomatik algıla</option></select>
  </div>
  <p class="mu">Zemin dengesi: düğmeye basın, 3 saniye boyunca bobini metal olmayan zeminde 5–20 cm aşağı yukarı sallayın.</p>
</section>

<section class="pn" id="mapbox">
  <h2>Harita (GPS)</h2>
  <div class="row">
    <button id="bRec">Kaydı başlat</button>
    <button id="bClr">Temizle</button>
    <button id="bCsv">CSV</button>
    <button id="bKml">KML</button>
    <label style="flex:0 0 auto"><input type="file" id="fImp" accept=".csv" hidden><button id="bImp" type="button">CSV yükle</button></label>
  </div>
  <div class="row mu"><span>Hücre</span>
    <select id="cell"><option>0.25</option><option selected>0.5</option><option>1</option><option>2</option></select>
    <span>m · Ölçek üst sınırı</span><input id="scl" type="number" value="40" min="5" style="max-width:90px">
  </div>
  <canvas id="map" width="900" height="620"></canvas>
  <div id="legend" style="margin-top:6px"></div>
  <div class="row mu"><span id="mInfo">Nokta: 0</span><span id="mTap" style="text-align:right"></span></div>
</section>

<section class="pn">
  <h2>Derinlik tahmini</h2>
  <div class="row">
    <select id="dCoil"></select>
    <select id="dTgt">
      <option value="0.0125">Sikke (2,5 cm)</option>
      <option value="0.025">Bilezik / küçük obje (5 cm)</option>
      <option value="0.05">Kutu (10 cm)</option>
      <option value="0.15" selected>Kazan (30 cm)</option>
      <option value="0.3">Sandık (60 cm)</option>
      <option value="0.75">Araç boyutu (1,5 m)</option>
    </select>
  </div>
  <div id="dOut" style="font-size:22px;font-weight:600"></div>
  <p class="mu">Yaklaşık değer: nötr toprak, 12 V besleme, iyi dengelenmiş cihaz. Mineralli toprak ve parazit derinliği düşürür.</p>
  <table id="dTab"></table>
</section>
</main>

<script>
"use strict";
// ---------- Bobin tablosu (firmware ile aynı sıra) ----------
const COILS=[
 {n:'30 cm',d:.30,N:19,L:298,R:.62,pw:80, f:1000,dl:12,id:'1k'},
 {n:'40 cm',d:.40,N:16,L:306,R:.69,pw:90, f:1000,dl:14,id:'2,2k'},
 {n:'50 cm',d:.50,N:14,L:310,R:.76,pw:100,f:800, dl:15,id:'3,3k'},
 {n:'60 cm',d:.60,N:13,L:321,R:.53,pw:110,f:800, dl:16,id:'4,7k'},
 {n:'70 cm',d:.70,N:11,L:281,R:.53,pw:120,f:600, dl:18,id:'6,8k'},
 {n:'1 m',  d:1.0,N:10,L:317,R:.72,pw:150,f:400, dl:20,id:'10k'},
 {n:'2,5 m',d:2.5,N:6, L:333,R:.54,pw:250,f:200, dl:30,id:'15k'},
 {n:'5 m',  d:5.0,N:4, L:328,R:.43,pw:300,f:100, dl:40,id:'22k'}];
const $=id=>document.getElementById(id);
COILS.forEach((c,i)=>{$('coilSel').add(new Option(c.n,i));$('dCoil').add(new Option(c.n+' bobin',i));});
$('dCoil').value=5;

// ---------- Fizik modeli (derinlik + simülasyon) ----------
function coilI(c){const Rt=c.R+1.0,L=c.L*1e-6,t=c.pw*1e-6;return 12/Rt*(1-Math.exp(-t*Rt/L));}
function snr(c,a,z,h=0){const R=c.d/2,S=c.N*coilI(c)*a**3*R**1.6/((R*R+z*z)**3);return S*Math.exp(-(h*h)/(R*R+z*z));}
const THR=snr(COILS[0],.0125,.28);
function maxDepth(c,a){let lo=0,hi=20;if(snr(c,a,0)<THR)return 0;for(let i=0;i<50;i++){const m=(lo+hi)/2;snr(c,a,m)>THR?lo=m:hi=m;}return lo;}
function depthUI(){
  const c=COILS[$('dCoil').value],a=+$('dTgt').value,z=maxDepth(c,a);
  $('dOut').textContent=z>0?('≈ '+z.toFixed(2)+' m'):'Algılanamaz (hedef bobine göre çok küçük)';
  let h='<tr><th>Bobin</th><th>Sikke</th><th>10 cm</th><th>30 cm</th><th>1,5 m</th></tr>';
  COILS.forEach(k=>{h+='<tr><td>'+k.n+'</td>'+[.0125,.05,.15,.75].map(x=>{const v=maxDepth(k,x);return '<td>'+(v?v.toFixed(2)+' m':'–')+'</td>'}).join('')+'</tr>'});
  $('dTab').innerHTML=h;
}
$('dCoil').onchange=$('dTgt').onchange=depthUI;depthUI();

// ---------- Ortak veri işleme ----------
let mode=null, rec=false, sens=5;
const pts=[]; let origin=null, last=null;
const spark=[];
function setConn(t,on){$('conn').textContent=t;$('conn').className=on?'on':'';}
function onSample(d){
  // d: {s,c,ci,b,f,n,la,lo,k,z,st}
  if(!d.f&&phoneLoc&&Date.now()-phoneLoc.t<5000&&$('usePh').checked){d.f=1;d.la=phoneLoc.la;d.lo=phoneLoc.lo;d.n='tel ±'+Math.round(phoneLoc.acc)+' m';}
  const s=Math.max(0,d.s||0);
  $('big').textContent=Math.round(s);
  $('barf').style.width=Math.min(100,s/(+$('scl').value||100)*100)+'%';
  $('vCoil').textContent=d.c||'–';
  $('vBat').textContent=d.b!=null?d.b.toFixed(1)+' V':'–';
  $('vGps').textContent=d.f?(typeof d.n==='string'?d.n:'✓ '+d.n+' uydu'):('yok ('+(d.n||0)+')');
  $('vGb').textContent=d.k!=null?d.k.toFixed(3):'–';
  $('vSens').textContent=d.z??sens;
  $('vSt').textContent=d.st||'ok';
  spark.push(s);if(spark.length>300)spark.shift();drawSpark();
  sound(s);
  if(d.f&&isFinite(d.la)&&isFinite(d.lo)){
    if(!origin)origin={la:d.la,lo:d.lo};
    const p=toXY(d.la,d.lo);last={x:p.x,y:p.y};
    if(rec){pts.push({x:p.x,y:p.y,s,la:d.la,lo:d.lo,t:Date.now()});dirty=true;}
  }
  mapReq();
}
function toXY(la,lo){return{x:(lo-origin.lo)*Math.cos(origin.la*Math.PI/180)*111320,y:(la-origin.la)*110540};}

// ---------- Grafik ----------
function drawSpark(){
  const cv=$('spark'),g=cv.getContext('2d'),W=cv.width,H=cv.height,mx=+$('scl').value||100;
  g.clearRect(0,0,W,H);g.strokeStyle='#2a3640';g.beginPath();g.moveTo(0,H*.5);g.lineTo(W,H*.5);g.stroke();
  g.strokeStyle='#f2b33d';g.lineWidth=2;g.beginPath();
  spark.forEach((v,i)=>{const x=i/299*W,y=H-Math.min(1,v/mx)*(H-4)-2;i?g.lineTo(x,y):g.moveTo(x,y);});g.stroke();
}

// ---------- Ses ----------
let ac=null,osc=null,gn=null,sndOn=false;
$('bSnd').onclick=()=>{
  if(!ac){ac=new (window.AudioContext||window.webkitAudioContext)();osc=ac.createOscillator();gn=ac.createGain();osc.type='square';gn.gain.value=0;osc.connect(gn).connect(ac.destination);osc.start();}
  sndOn=!sndOn;ac.resume();$('bSnd').textContent=sndOn?'Ses açık':'Ses kapalı';$('bSnd').classList.toggle('on',sndOn);
};
function sound(s){if(!gn)return;const t=ac.currentTime;
  if(!sndOn||s<8){gn.gain.setTargetAtTime(0,t,.02);return;}
  osc.frequency.setTargetAtTime(Math.min(1800,250+s*12),t,.02);gn.gain.setTargetAtTime(.08,t,.02);}

// ---------- Harita ----------
let dirty=true,raf=0,view=null;
function mapReq(){if(!raf)raf=requestAnimationFrame(drawMap);}
function color(v){const st=[[29,78,137],[43,179,163],[201,214,74],[242,179,61],[229,83,75]];v=Math.max(0,Math.min(1,v))*(st.length-1);const i=Math.min(st.length-2,Math.floor(v)),f=v-i;return 'rgb('+st[i].map((c,k)=>Math.round(c+(st[i+1][k]-c)*f)).join(',')+')';}
function drawMap(){
  raf=0;const cv=$('map'),r=cv.getBoundingClientRect();
  if(cv.width!==Math.round(r.width*devicePixelRatio)){cv.width=Math.round(r.width*devicePixelRatio);cv.height=Math.round(r.height*devicePixelRatio);}
  const g=cv.getContext('2d'),W=cv.width,H=cv.height,cell=+$('cell').value,mx=+$('scl').value||100;
  g.fillStyle='#0b1013';g.fillRect(0,0,W,H);
  let x0=-5,x1=5,y0=-5,y1=5;
  for(const p of pts){x0=Math.min(x0,p.x);x1=Math.max(x1,p.x);y0=Math.min(y0,p.y);y1=Math.max(y1,p.y);}
  if(last){x0=Math.min(x0,last.x);x1=Math.max(x1,last.x);y0=Math.min(y0,last.y);y1=Math.max(y1,last.y);}
  const pad=2,sc=Math.min(W/(x1-x0+2*pad),H/(y1-y0+2*pad));
  const cx=(x0+x1)/2,cy=(y0+y1)/2,X=x=>W/2+(x-cx)*sc,Y=y=>H/2-(y-cy)*sc;
  view={X,Y,sc,cx,cy,W,H};
  // ızgara
  const step=[1,2,5,10,20,50,100].find(s=>s*sc>40)||100;
  g.strokeStyle='#18232b';g.lineWidth=1;g.beginPath();
  for(let x=Math.floor((cx-W/2/sc)/step)*step;x<cx+W/2/sc;x+=step){g.moveTo(X(x),0);g.lineTo(X(x),H);}
  for(let y=Math.floor((cy-H/2/sc)/step)*step;y<cy+H/2/sc;y+=step){g.moveTo(0,Y(y));g.lineTo(W,Y(y));}
  g.stroke();
  // hücreler (maksimum)
  const grid=new Map();
  for(const p of pts){const k=Math.floor(p.x/cell)+','+Math.floor(p.y/cell);grid.set(k,Math.max(grid.get(k)||0,p.s));}
  for(const [k,v] of grid){const [i,j]=k.split(',').map(Number);g.fillStyle=color(v/mx);g.globalAlpha=.25+.75*Math.min(1,v/mx);
    g.fillRect(X(i*cell),Y((j+1)*cell),Math.max(1,cell*sc),Math.max(1,cell*sc));}
  g.globalAlpha=1;
  // iz
  g.strokeStyle='rgba(230,237,242,.12)';g.beginPath();pts.forEach((p,i)=>i?g.lineTo(X(p.x),Y(p.y)):g.moveTo(X(p.x),Y(p.y)));g.stroke();
  if(last){g.fillStyle='#fff';g.beginPath();g.arc(X(last.x),Y(last.y),6*devicePixelRatio,0,7);g.fill();}
  // ölçek çubuğu
  g.fillStyle='#e6edf2';g.fillRect(12,H-16,step*sc,3);g.font=(12*devicePixelRatio)+'px system-ui';g.fillText(step+' m',12,H-22);
  g.fillText('K ↑',W-40*devicePixelRatio,22*devicePixelRatio);
  $('mInfo').textContent='Nokta: '+pts.length+(rec?' · kayıt açık':'');
}
$('map').addEventListener('pointerdown',e=>{
  if(!view||!pts.length)return;const r=e.target.getBoundingClientRect();
  const px=(e.clientX-r.left)*devicePixelRatio,py=(e.clientY-r.top)*devicePixelRatio;
  const x=(px-view.W/2)/view.sc+view.cx,y=-(py-view.H/2)/view.sc+view.cy;
  let b=null,bd=1e9;for(const p of pts){const d=(p.x-x)**2+(p.y-y)**2;if(d<bd){bd=d;b=p;}}
  if(b)$('mTap').textContent='En yakın: '+Math.round(b.s)+' · '+b.la.toFixed(6)+', '+b.lo.toFixed(6);
});
window.addEventListener('resize',mapReq);
$('cell').onchange=$('scl').onchange=mapReq;
$('bRec').onclick=()=>{rec=!rec;$('bRec').textContent=rec?'Kaydı durdur':'Kaydı başlat';$('bRec').classList.toggle('on',rec);mapReq();};
$('bClr').onclick=()=>{if(pts.length&&!confirm('Tüm kayıtlı noktalar silinsin mi?'))return;pts.length=0;origin=null;last=null;mapReq();};
function dl(name,txt,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([txt],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}
const stamp=()=>new Date().toISOString().slice(0,16).replace(/[:T]/g,'-');
$('bCsv').onclick=()=>dl('tarama-'+stamp()+'.csv','zaman,enlem,boylam,sinyal\n'+pts.map(p=>[new Date(p.t).toISOString(),p.la.toFixed(7),p.lo.toFixed(7),p.s.toFixed(1)].join(',')).join('\n'),'text/csv');
$('bKml').onclick=()=>{
  const mx=+$('scl').value||100,hex=v=>{const m=color(v/mx).match(/\d+/g).map(Number);return 'ff'+m.reverse().map(n=>n.toString(16).padStart(2,'0')).join('');};
  const pm=pts.filter((p,i)=>i%2==0||p.s>mx*.2).map(p=>'<Placemark><description>'+p.s.toFixed(0)+'</description><Style><IconStyle><color>'+hex(p.s)+'</color><scale>0.4</scale></IconStyle></Style><Point><coordinates>'+p.lo.toFixed(7)+','+p.la.toFixed(7)+',0</coordinates></Point></Placemark>').join('');
  dl('tarama-'+stamp()+'.kml','<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>PI tarama</name>'+pm+'</Document></kml>','application/vnd.google-earth.kml+xml');
};
$('bImp').onclick=()=>$('fImp').click();
$('fImp').onchange=async e=>{const f=e.target.files[0];if(!f)return;const lines=(await f.text()).trim().split(/\r?\n/).slice(1);
  for(const l of lines){const [t,la,lo,s]=l.split(',');if(!isFinite(+la))continue;if(!origin)origin={la:+la,lo:+lo};const p=toXY(+la,+lo);pts.push({x:p.x,y:p.y,s:+s,la:+la,lo:+lo,t:Date.parse(t)||Date.now()});}
  mapReq();e.target.value='';};

// ---------- Komutlar ----------
async function cmd(c){
  if(mode==='wifi'){try{await fetch(base()+'/cmd?c='+encodeURIComponent(c));}catch(e){}}
  else if(mode==='ble'&&window.AndroidBridge){AndroidBridge.bleSend(c);}
  else if(mode==='ble'&&bleRx){try{await bleRx.writeValue(new TextEncoder().encode(c+'\n'));}catch(e){}}
  else if(mode==='sim')simCmd(c);
}
$('bZero').onclick=()=>cmd('zero');
$('bGb').onclick=()=>cmd('gb');
$('sens').oninput=e=>{sens=+e.target.value;$('vSens').textContent=sens;cmd('sens='+sens);};
$('coilSel').onchange=e=>cmd('coil='+e.target.value);

// ---------- Wi-Fi ----------
const base=()=>location.protocol.startsWith('http')&&/^192\.168\.4\.1$/.test(location.hostname)?'':$('ip').value.replace(/\/$/,'');
function stopAll(){if(mode==='ble'&&window.AndroidBridge)AndroidBridge.bleDisconnect();mode=null;simStop();if(bleDev&&bleDev.gatt.connected)bleDev.gatt.disconnect();['bWifi','bBle','bSim'].forEach(b=>$(b).classList.remove('on'));setConn('Bağlı değil',false);}
$('bWifi').onclick=async()=>{const was=mode==='wifi';stopAll();if(was)return;mode='wifi';$('bWifi').classList.add('on');setConn('Wi-Fi bağlanıyor…',false);
  let fails=0;while(mode==='wifi'){try{const r=await fetch(base()+'/data',{cache:'no-store'});onSample(await r.json());fails=0;setConn('Wi-Fi',true);}catch(e){if(++fails>5)setConn('Wi-Fi: cihaz yanıt vermiyor',false);await new Promise(r=>setTimeout(r,500));}
    await new Promise(r=>setTimeout(r,50));}};

// ---------- Bluetooth (Nordic UART) ----------
const NUS='6e400001-b5a3-f393-e0a9-e50e24dcca9e',NUS_RX='6e400002-b5a3-f393-e0a9-e50e24dcca9e',NUS_TX='6e400003-b5a3-f393-e0a9-e50e24dcca9e';
let bleDev=null,bleRx=null,bleBuf='';
$('bBle').onclick=async()=>{
  if(mode==='ble'){stopAll();return;}
  if(window.AndroidBridge){stopAll();mode='ble';$('bBle').classList.add('on');setConn('Bluetooth aranıyor…',false);AndroidBridge.bleConnect();return;}
  if(!navigator.bluetooth){alert('Bu tarayıcı Bluetooth desteklemiyor. Android Chrome kullanın ya da Wi-Fi ile bağlanın.');return;}
  stopAll();
  try{bleDev=await navigator.bluetooth.requestDevice({filters:[{namePrefix:'PI-Dedektor'}],optionalServices:[NUS]});
    const sv=await (await bleDev.gatt.connect()).getPrimaryService(NUS);
    bleRx=await sv.getCharacteristic(NUS_RX);const tx=await sv.getCharacteristic(NUS_TX);
    tx.addEventListener('characteristicvaluechanged',e=>{bleBuf+=new TextDecoder().decode(e.target.value);let i;
      while((i=bleBuf.indexOf('\n'))>=0){const l=bleBuf.slice(0,i);bleBuf=bleBuf.slice(i+1);try{onSample(JSON.parse(l));}catch(_){}}
      if(bleBuf.length>2000)bleBuf='';});
    await tx.startNotifications();
    bleDev.addEventListener('gattserverdisconnected',()=>{if(mode==='ble')stopAll();});
    mode='ble';$('bBle').classList.add('on');setConn('Bluetooth',true);
  }catch(e){setConn('Bluetooth hata: '+e.message,false);}
};

// ---------- Yerel program köprüleri (Android / Windows) ----------
window.onBridgeData=line=>{if(mode!=='ble')return;try{onSample(JSON.parse(line));}catch(_){}};
window.onBridgeStatus=(t,on)=>{setConn(t,on);if(!on&&mode==='ble'&&/kesildi|bulunamadı|hata/i.test(t)){mode=null;$('bBle').classList.remove('on');}};
let phoneLoc=null;
window.onPhoneLocation=(la,lo,acc)=>{phoneLoc={la,lo,acc,t:Date.now()};};
if(!window.AndroidBridge&&navigator.geolocation&&window.isSecureContext&&/Android|iPhone/i.test(navigator.userAgent)){
  try{navigator.geolocation.watchPosition(p=>window.onPhoneLocation(p.coords.latitude,p.coords.longitude,p.coords.accuracy),()=>{},{enableHighAccuracy:true});}catch(_){}}

// ---------- Simülasyon ----------
let simT=null,sim=null;
function simStart(){
  const tg=[];for(let i=0;i<6;i++)tg.push({x:1.5+Math.random()*9,y:1.5+Math.random()*9,a:[.0125,.025,.05,.15,.15,.3][i],z:[.05,.1,.25,.5,.9,1.2][i]});
  sim={tg,t:0,ci:5,base:0,k:0,gbk:.812,line:0,x:0,y:0,dir:1,la0:39.92,lo0:32.85};
  if(!rec)$('bRec').click();
  simT=setInterval(simStep,50);
}
function simStop(){clearInterval(simT);simT=null;}
function simCmd(c){if(!sim)return;if(c==='zero')sim.base=sim.lastRaw||0;
  if(c==='gb'){sim.gbk=.8+Math.random()*.1;}if(c.startsWith('sens='))sens=+c.slice(5);
  if(c.startsWith('coil='))sim.ci=c==='coil=auto'?5:+c.slice(5);}
function simStep(){
  const s=sim,c=COILS[s.ci],v=3*.05; // 3 m/s (hızlandırılmış demo)
  s.x+=v*s.dir;if(s.x>12||s.x<0){s.dir*=-1;s.x=Math.max(0,Math.min(12,s.x));s.y+=Math.max(.3,c.d*.4);if(s.y>12)s.y=0;}
  let S=0;for(const t of s.tg)S+=snr(c,t.a,t.z,Math.hypot(t.x-s.x,t.y-s.y));
  const g=Math.pow(1.5,sens-5);
  const gauss=()=>Math.sqrt(-2*Math.log(Math.random()+1e-9))*Math.cos(6.283*Math.random());
  const raw=S/THR*10*g+gauss()*1.5+Math.sin(s.t/200)*2;s.lastRaw=raw;s.t++;
  s.gx=(s.gx||0)*.98+gauss()*.02;s.gy=(s.gy||0)*.98+gauss()*.02;const nx=s.x+s.gx,ny=s.y+s.gy; // GPS sapması (yavaş)
  onSample({s:raw-(s.base||0),c:c.n+' (sim)',b:12.4-s.t/50000,f:1,n:9,la:s.la0+ny/110540,lo:s.lo0+nx/(111320*Math.cos(s.la0*Math.PI/180)),k:s.gbk,z:sens,st:'simülasyon'});
}
$('bSim').onclick=()=>{const was=mode==='sim';stopAll();if(was)return;mode='sim';$('bSim').classList.add('on');setConn('Simülasyon',true);simStart();};

// Cihazdan açıldıysa otomatik Wi-Fi
if(location.protocol.startsWith('http')&&location.hostname==='192.168.4.1')$('bWifi').click();
drawSpark();mapReq();
</script>
</body>
</html>
)rawhtml";

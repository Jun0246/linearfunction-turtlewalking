const $=id=>document.getElementById(id);
const colors=['#26735b','#d17a43','#527fc1','#9b65ac','#ba5674','#8b8730'];
let a=1,b=-3,t=0,playing=false,last=0,nextId=2;
let turtles=[{id:1,a:1,b:-3,color:colors[0]}];
const fmt=n=>String(n).replace('-', '−');
const equation=(a,b)=>'y = '+(a===0?fmt(b):(a===1?'x':a===-1?'−x':fmt(a)+'x')+(b===0?'':b>0?' + '+b:' − '+Math.abs(b)));
const tex=(a,b)=>'y = '+(a===0?String(b):(a===1?'x':a===-1?'-x':a+'x')+(b===0?'':b>0?' + '+b:' - '+Math.abs(b)));
const math=(a,b)=>window.katex?katex.renderToString(tex(a,b),{throwOnError:false}):`<span class="math">${equation(a,b)}</span>`;
// 눈금 간격: 1, 2, 4, 5, 10, 20, 25, 50 … 중 v 이상인 가장 작은 값
function nice(v){for(let p=1;;p*=10)for(const m of [1,2,4,5])if(m*p>=v)return m*p;}
function setup(id){const canvas=$(id),r=canvas.getBoundingClientRect(),d=devicePixelRatio||1;canvas.width=r.width*d;canvas.height=r.height*d;const c=canvas.getContext('2d');c.scale(d,d);return {c,w:r.width,h:r.height};}
function text(c,s,x,y,color='#849087',size=10,align='center'){c.fillStyle=color;c.font=`${size}px "Noto Sans KR", sans-serif`;c.textAlign=align;c.fillText(s,x,y);}
function line(c,x,y,X,Y,color,width=1,dash=[]){c.beginPath();c.setLineDash(dash);c.strokeStyle=color;c.lineWidth=width;c.moveTo(x,y);c.lineTo(X,Y);c.stroke();c.setLineDash([]);}

function dot(c,x,y,r,color){c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=color;c.fill();}
function turtle(c,x,y,color,direction){
 c.save();c.translate(x,y);c.scale(direction<0?-1:1,1);c.fillStyle=color;
 for(const [lx,ly] of [[-10,-9],[8,-9],[-10,9],[8,9]]){c.beginPath();c.ellipse(lx,ly,5,3,0,0,Math.PI*2);c.fill();}
 dot(c,20,-1,7,color);c.beginPath();c.moveTo(-15,-3);c.lineTo(-22,1);c.lineTo(-15,4);c.fill();
 c.beginPath();c.ellipse(0,0,17,12,0,0,Math.PI*2);c.fill();c.strokeStyle='#ffffff99';c.lineWidth=1.5;c.beginPath();c.ellipse(0,0,10,8,0,0,Math.PI*2);c.moveTo(-10,0);c.lineTo(10,0);c.moveTo(0,-8);c.lineTo(0,8);c.stroke();dot(c,23,-3,1.5,'#203d33');c.restore();
}
function renderTracks(){
 $('tracks').innerHTML=turtles.map(q=>`<article class="track" style="--turtle:${q.color}"><div class="track-heading"><strong>● 거북이 ${q.id}</strong><span>${math(q.a,q.b)}</span><button class="remove" data-id="${q.id}" aria-label="거북이 ${q.id} 삭제" ${turtles.length===1?'disabled':''}>×</button></div><div class="track-details">속도 ${fmt(q.a)} m/s · 출발 ${fmt(q.b)} m <span id="position-${q.id}"></span></div><canvas id="walk-${q.id}" aria-label="거북이 ${q.id}의 수직선"></canvas></article>`).join('');
 $('graph-legend').innerHTML=turtles.map(q=>`<span style="color:${q.color}">● 거북이 ${q.id} · ${math(q.a,q.b)}</span>`).join('');
 $('count').textContent=`${turtles.length} / 6`;$('add').disabled=turtles.length>=6;
 $('tracks').querySelectorAll('.remove').forEach(btn=>btn.onclick=()=>{if(turtles.length===1)return;turtles=turtles.filter(q=>q.id!==+btn.dataset.id);renderTracks();draw();});
}
function draw(){
 const vals=turtles.flatMap(q=>[q.b,q.a*10+q.b]),ymin=Math.min(-2,...vals)-2,ymax=Math.max(2,...vals)+2;
 const extent=Math.max(10,...vals.map(Math.abs)),step=nice(Math.max((ymax-ymin)/9,2*extent/14)),bound=Math.ceil(extent/step)*step;
 for(const q of turtles){
 const {c,w}=setup('walk-'+q.id),px=v=>34+(v+bound)/(2*bound)*(w-68),y=q.a*t+q.b;
 line(c,20,48,w-20,48,'#b8c7b9');
 for(let v=-bound;v<=bound;v+=step){line(c,px(v),44,px(v),53,'#b8c7b9');text(c,fmt(v),px(v),69,v===0?'#26735b':'#849087');}
 dot(c,px(q.b),48,4,q.color);line(c,px(q.b),48,px(y),48,q.color,3);turtle(c,px(y),30,q.color,q.a);
 $('position-'+q.id).textContent=`현재 ${fmt(y.toFixed(1))} m · ${q.a>0?'오른쪽 →':q.a<0?'← 왼쪽':'정지'}`;
 }
 const {c,w,h}=setup('graph'),L=45,R=w-22,T=30,B=h-35;
 const low=Math.floor(ymin/step)*step,high=Math.ceil(ymax/step)*step;
 const X=v=>L+v/10*(R-L),Y=v=>B-(v-low)/(high-low)*(B-T);
 for(let v=low;v<=high;v+=step){line(c,L,Y(v),R,Y(v),'#edf1eb');text(c,fmt(v),L-8,Y(v)+3,'#849087',10,'right');}
 for(let v=0;v<=10;v++){line(c,X(v),T,X(v),B,'#edf1eb');text(c,v,X(v),B+17);}
 line(c,L,T,L,B,'#a0b2a5');line(c,L,Y(0),R,Y(0),'#a0b2a5');text(c,'위치 y (m)',L,T-13,'#708277',10,'left');text(c,'시간 x (s)',R,h-2,'#708277',10,'right');line(c,X(t),T,X(t),B,'#9faea3',1,[3,4]);
 for(const q of turtles){c.globalAlpha=.4;line(c,X(0),Y(q.b),X(10),Y(q.a*10+q.b),q.color,2,[5,5]);c.globalAlpha=1;if(t>0)line(c,X(0),Y(q.b),X(t),Y(q.a*t+q.b),q.color,2.5);dot(c,X(0),Y(q.b),4,q.color);dot(c,X(t),Y(q.a*t+q.b),5,q.color);}
 // 평행이동 표시: 같은 속도로 원점에서 출발한 거북이(y = ax)가 있으면 그 그래프와의 간격 b를 그린다
 for(const q of turtles){if(q.b===0)continue;const ref=turtles.find(r=>r.b===0&&r.a===q.a);if(!ref)continue;const x=X(t),y0=Y(ref.a*t),y1=Y(q.a*t+q.b),right=x>R-40;line(c,x,y0,x,y1,q.color,1.5,[2,3]);text(c,(q.b>0?'+':'')+fmt(q.b),x+(right?-8:8),(y0+y1)/2+4,q.color,12,right?'right':'left');}
 $('time').textContent=t.toFixed(1)+' s';$('time-range').value=t;
}
function update(){
 $('equation').innerHTML=math(a,b);
 $('slope-info').textContent=a===0?'a = 0이면 위치가 일정한 수평선입니다. 이때는 상수함수입니다.':`a = ${fmt(a)} ${a>0?'>':'<'} 0: 그래프는 오른쪽 ${a>0?'위':'아래'}로 향하는 직선입니다. 속도가 빠를수록, 즉 a의 절댓값이 클수록 그래프는 y축에 가까워집니다.`;
 $('shift-info').textContent=a===0?'속도가 0이면 일차함수가 아닙니다. 속도를 0이 아닌 값으로 바꿔 보세요.':b===0?`${equation(a,0)} 는 원점에서 출발하는 기준 거북이입니다. 출발 위치만 바꾼 거북이를 추가해 비교해 보세요.`:`${equation(a,b)} 의 그래프는 ${equation(a,0)} 의 그래프를 y축 방향으로 ${fmt(b)}만큼 평행이동한 직선입니다. 속도가 같은 두 거북이는 항상 ${Math.abs(b)} m 떨어져 있습니다.`;
}
function preset(list){turtles=list.map(([a,b],i)=>({id:i+1,a,b,color:colors[i]}));nextId=list.length+1;t=0;pause();renderTracks();draw();}
$('preset-shift').onclick=()=>preset([[2,0],[2,4],[2,-4]]);
$('preset-slope').onclick=()=>preset([[1,0],[3,0],[-1,0],[-3,0]]);
function pause(){playing=false;$('play').textContent=t>=10?'↺ 함께 다시 산책':'▶ 함께 산책 시작';$('status').textContent=t>=10?'산책 완료':t>0?'잠시 멈춤':'출발 준비';}
for(const [id,set] of [['speed',v=>a=v],['start',v=>b=v]])for(const suffix of ['', '-range'])$(id+suffix).addEventListener('input',e=>{if(e.target.value===''||!Number.isFinite(e.target.valueAsNumber))return;const v=Math.min(+e.target.max,Math.max(+e.target.min,e.target.valueAsNumber));set(v);$(id).value=v;$(id+'-range').value=v;update();});
$('add').onclick=()=>{if(turtles.length>=6)return;const color=colors.find(color=>!turtles.some(q=>q.color===color));turtles.push({id:nextId++,a,b,color});t=0;pause();renderTracks();draw();};
$('play').onclick=()=>{if(playing){pause();return;}if(t>=10)t=0;playing=true;last=performance.now();$('play').textContent='Ⅱ 잠시 멈춤';$('status').textContent='함께 산책 중';};
$('reset').onclick=()=>{t=0;pause();draw();};
$('time-range').oninput=e=>{t=+e.target.value;pause();draw();};
function frame(now){if(playing){t=Math.min(10,t+(now-last)/1000);if(t>=10)pause();draw();}last=now;requestAnimationFrame(frame);}
function syncStep(){
 let step;try{const m=window.parent!==window&&parent.document.querySelector('[data-turtle-step]');step=m&&m.dataset.turtleStep;}catch(e){}
 $('presets').hidden=step==='1';$('preset-slope').hidden=step==='3';$('preset-shift').hidden=step==='2';
}
setInterval(syncStep,300);syncStep();
window.onKatex=()=>{renderTracks();update();draw();};
window.addEventListener('resize',draw);renderTracks();update();draw();requestAnimationFrame(frame);

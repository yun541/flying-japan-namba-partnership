/* =====================================================================
   FLYING JAPAN 제안서 동작 엔진 · deck.js  (kit v2.0 · 2026-11-18)
   - 이 파일은 수정 금지. 설정은 <html> 속성으로만 바꾼다.
     data-lang      : 처음 보일 언어 (ja | ko). 일본 고객이면 ja
     data-pdf       : PDF 파일 이름 앞부분. 예) "yamaya_proposal" → yamaya_proposal_ja.pdf
     data-title-ko  : 한국어 화면일 때 브라우저 탭 제목
     data-title-ja  : 일본어 화면일 때 브라우저 탭 제목
   - 기능: 1600×900 슬라이드 축소 표시 / 1099px 이하 문서형 / 언어 전환(#ja-p3 해시 유지)
           / 이전·다음 / 발표 모드(전체화면·키보드·클릭·스와이프) / PDF 버튼
   ===================================================================== */
(function(){
  const root=document.documentElement;
  const slides=[...document.querySelectorAll('.slide')];
  slides.forEach(s=>{const w=document.createElement('div');w.className='wrap';s.parentNode.insertBefore(w,s);w.appendChild(s);});
  const wraps=[...document.querySelectorAll('.wrap')];
  const mq=window.matchMedia('(max-width:1099px)');
  // 넓은 도식은 모바일에서 가로 스크롤 상자로 감싼다
  document.querySelectorAll('.map,.lane,.gantt,.chev,table.t:not(.ctab),.devs,.hscroll-me').forEach(el=>{const h=document.createElement('div');h.className='hscroll';el.parentNode.insertBefore(h,el);h.appendChild(el);});
  function fit(){if(root.classList.contains('pres')){pfit();return;}if(mq.matches){root.classList.add('m');wraps.forEach(w=>{w.style.width='';w.style.height='';w.firstChild.style.transform='';});return;}root.classList.remove('m');const cw=document.documentElement.clientWidth||window.innerWidth;const W=Math.min(cw-16,1600);const k=W/1600;wraps.forEach(w=>{w.style.width=W+'px';w.style.height=(900*k)+'px';w.firstChild.style.transform='scale('+k+')';});}
  fit();addEventListener('resize',fit);
  let target=null;
  function cur(){if(target!==null)return target;let best=0,bd=1e9;wraps.forEach((w,i)=>{const d=Math.abs(w.getBoundingClientRect().top-64);if(d<bd){bd=d;best=i}});return best}
  const pg=document.getElementById('pg');
  function setHash(i){try{history.replaceState(null,'','#'+root.dataset.lang+'-p'+(i+1))}catch(e){}}
  let st;function upd(){const i=cur();if(pg)pg.textContent=(i+1)+' / '+wraps.length;clearTimeout(st);st=setTimeout(()=>{target=null;setHash(cur())},250)}
  addEventListener('scroll',upd,{passive:true});
  function go(i){i=Math.max(0,Math.min(wraps.length-1,i));target=i;if(pg)pg.textContent=(i+1)+' / '+wraps.length;window.scrollTo({top:wraps[i].offsetTop-64,behavior:'smooth'});}

  // ---- PDF : 같은 폴더에 {data-pdf}_{lang}.pdf 가 있으면 내려받기, 없으면 인쇄 ----
  const pdf=document.getElementById('pdf');
  const pdfBase=root.dataset.pdf||'proposal';
  function pdfHref(){return pdfBase+'_'+(root.dataset.lang||'ja')+'.pdf'}
  if(pdf){pdf.setAttribute('href',pdfHref());
  pdf.addEventListener('click',e=>{e.preventDefault();const h=pdfHref();
    if(location.protocol==='file:'){window.print();return}
    fetch(h,{method:'HEAD'}).then(r=>{if(r.ok){const a=document.createElement('a');a.href=h;a.download=h;document.body.appendChild(a);a.click();a.remove()}else window.print()}).catch(()=>window.print())});}

  // ---- 발표 모드 ----
  let pi=0,uiT;
  const ppg=document.getElementById('ppg');
  function pfit(){const W=innerWidth,H=innerHeight,k=Math.min(W/1600,H/900);wraps.forEach((w,i)=>{w.classList.toggle('cur',i===pi);if(i===pi){w.style.width=(1600*k)+'px';w.style.height=(900*k)+'px';w.style.left=((W-1600*k)/2)+'px';w.style.top=((H-900*k)/2)+'px';w.firstChild.style.transform='scale('+k+')'}});if(ppg)ppg.textContent=(pi+1)+' / '+wraps.length}
  function pgo(i){pi=Math.max(0,Math.min(wraps.length-1,i));pfit();showUI()}
  function showUI(){root.classList.add('ui');clearTimeout(uiT);uiT=setTimeout(()=>root.classList.remove('ui'),2200)}
  function enterPres(){pi=cur();root.classList.add('pres');pfit();showUI();const el=document.documentElement;if(el.requestFullscreen){el.requestFullscreen().catch(()=>{})}else if(el.webkitRequestFullscreen){try{el.webkitRequestFullscreen()}catch(e){}}}
  function exitPres(){if(!root.classList.contains('pres'))return;root.classList.remove('pres','ui');wraps.forEach(w=>{w.classList.remove('cur');w.style.left='';w.style.top=''});fit();target=null;window.scrollTo({top:wraps[pi].offsetTop-64});setHash(pi);upd();if(document.fullscreenElement&&document.exitFullscreen)document.exitFullscreen().catch(()=>{})}
  const $=id=>document.getElementById(id);
  if($('pres'))$('pres').onclick=enterPres;
  if($('pexit'))$('pexit').onclick=e=>{e.stopPropagation();exitPres()};
  if($('pprev'))$('pprev').onclick=e=>{e.stopPropagation();pgo(pi-1)};
  if($('pnext'))$('pnext').onclick=e=>{e.stopPropagation();pgo(pi+1)};
  document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement)exitPres()});
  $('deck').addEventListener('click',e=>{if(!root.classList.contains('pres'))return;if(e.target.closest('a,button'))return;(e.clientX>innerWidth/2)?pgo(pi+1):pgo(pi-1)});
  addEventListener('mousemove',()=>{if(root.classList.contains('pres'))showUI()});
  let tx=null;addEventListener('touchstart',e=>{if(root.classList.contains('pres'))tx=e.touches[0].clientX},{passive:true});
  addEventListener('touchend',e=>{if(!root.classList.contains('pres')||tx===null)return;const dx=e.changedTouches[0].clientX-tx;tx=null;if(Math.abs(dx)>40){dx<0?pgo(pi+1):pgo(pi-1)}else showUI()},{passive:true});
  if($('prev'))$('prev').onclick=()=>go(cur()-1);
  if($('next'))$('next').onclick=()=>go(cur()+1);
  addEventListener('keydown',e=>{if(root.classList.contains('pres')){if(['ArrowRight','PageDown','ArrowDown',' ','Enter'].includes(e.key)){e.preventDefault();pgo(pi+1)}else if(['ArrowLeft','PageUp','ArrowUp','Backspace'].includes(e.key)){e.preventDefault();pgo(pi-1)}else if(e.key==='Escape'){exitPres()}return}if(['ArrowRight','PageDown','ArrowDown'].includes(e.key)){e.preventDefault();go(cur()+1)}if(['ArrowLeft','PageUp','ArrowUp'].includes(e.key)){e.preventDefault();go(cur()-1)}});

  // ---- 언어 전환 : 저장하지 않음(항상 data-lang 기본 언어로 열림) ----
  function setLang(l,keep){const i=keep!==undefined?keep:cur();root.dataset.lang=l;root.lang=l;document.querySelectorAll('.seg button').forEach(b=>b.classList.toggle('on',b.dataset.l===l));const t=l==='ja'?root.dataset.titleJa:root.dataset.titleKo;if(t)document.title=t;if(pdf)pdf.setAttribute('href',pdfHref());fit();window.scrollTo({top:wraps[i].offsetTop-64});setHash(i)}
  document.querySelectorAll('.seg button').forEach(b=>b.onclick=()=>setLang(b.dataset.l));
  document.querySelectorAll('.seg button').forEach(b=>b.classList.toggle('on',b.dataset.l===root.dataset.lang));
  const m=location.hash.match(/^#(ko|ja)(?:-p(\d+))?$/);
  if(m){setTimeout(()=>setLang(m[1],m[2]?Math.min(wraps.length,+m[2])-1:0),50)}
  upd();

  // ---- 휴대폰 목업 속 실시간 시계(.clock) : 캡처 재사용 방지용 ----
  const ck=document.querySelector('.clock');
  function tick(){const d=new Date(),p=n=>String(n).padStart(2,'0');if(ck)ck.textContent=d.getFullYear()+'.'+p(d.getMonth()+1)+'.'+p(d.getDate())+' '+p(d.getHours())+':'+p(d.getMinutes())+':'+p(d.getSeconds());}
  tick();setInterval(tick,1000);
})();

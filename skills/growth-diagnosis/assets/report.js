const printButton=document.querySelector('.print');
if(printButton) printButton.addEventListener('click',()=>window.print());
const copy=document.querySelector('.copy-brief');
if(copy) copy.addEventListener('click',async()=>{
 const isZh=(document.documentElement.lang||'').toLowerCase().startsWith('zh');
 const text=document.querySelector('#discussion-text').textContent;
 const status=document.querySelector('.copy-status');
 try{
  if(!navigator.clipboard)throw new Error('clipboard unavailable');
  await Promise.race([navigator.clipboard.writeText(text),new Promise((_,reject)=>setTimeout(()=>reject(new Error('clipboard timeout')),1200))]);
  status.textContent=isZh?'讨论要点已复制，可以粘贴发送。':'Summary copied to clipboard.';
 }catch{
  document.querySelector('.brief').open=true;
  status.textContent=isZh?'请在下方选择并复制讨论要点。':'Select and copy the summary below.';
  document.querySelector('.brief').scrollIntoView({behavior:'smooth',block:'center'});
 }
});
const links=[...document.querySelectorAll('.section-nav a')];
function updateNavigation(){
 if(!links.length)return;
 let active=links[0];
 for(const link of links){const el=document.querySelector(link.hash);if(el&&el.getBoundingClientRect().top<=140)active=link;}
 if(window.scrollY>0 && window.scrollY+innerHeight>=document.documentElement.scrollHeight-8)active=links.at(-1);
 links.forEach(a=>{const current=a===active;a.classList.toggle('active',current);if(current)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});
}
let scheduled=false;
window.addEventListener('scroll',()=>{if(!scheduled){scheduled=true;requestAnimationFrame(()=>{updateNavigation();scheduled=false;});}},{passive:true});
window.addEventListener('resize',updateNavigation);updateNavigation();

(()=>{
 const toc=[...document.querySelectorAll('.v5 nav.toc a[href^="#"]')];
 if(toc.length){
  const secs=toc.map(a=>document.querySelector(a.hash)).filter(Boolean);
  let busy=false;
  const mark=()=>{busy=false;let cur=null;for(const s of secs){if(s.getBoundingClientRect().top<=120)cur=s;}
   toc.forEach(a=>{const on=cur&&a.hash==='#'+cur.id;a.classList.toggle('active',on);if(on)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});};
  addEventListener('scroll',()=>{if(!busy){busy=true;requestAnimationFrame(mark);}},{passive:true});mark();
 }
 const ds=[...document.querySelectorAll('.v5 details')];const was=new Map();
 addEventListener('beforeprint',()=>ds.forEach(d=>{was.set(d,d.open);d.open=true;}));
 addEventListener('afterprint',()=>ds.forEach(d=>{d.open=was.get(d);}));
})();

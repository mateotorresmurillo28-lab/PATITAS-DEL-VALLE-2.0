document.addEventListener('DOMContentLoaded',()=>{
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const revealItems=document.querySelectorAll('.reveal');
  if(reduced||!('IntersectionObserver'in window)) revealItems.forEach(el=>el.classList.add('visible'));
  else {
    document.documentElement.classList.add('motion-ready');
    const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{
      if(entry.isIntersecting){entry.target.classList.add('visible');observer.unobserve(entry.target)}
    }),{threshold:.12,rootMargin:'0px 0px -35px 0px'});
    revealItems.forEach((el,index)=>{el.style.setProperty('--reveal-delay',`${Math.min(index%4,3)*85}ms`);observer.observe(el)});
  }

  const progress=document.createElement('div');progress.className='scroll-progress';progress.setAttribute('aria-hidden','true');document.body.append(progress);
  let queued=false;
  const updateProgress=()=>{const room=document.documentElement.scrollHeight-innerHeight;progress.style.width=`${room>0?(scrollY/room)*100:0}%`;queued=false};
  addEventListener('scroll',()=>{if(!queued){requestAnimationFrame(updateProgress);queued=true}},{passive:true});updateProgress();

  if(!reduced&&matchMedia('(hover:hover) and (pointer:fine)').matches){
    document.querySelectorAll('[data-tilt]').forEach(card=>{
      card.addEventListener('pointermove',event=>{const box=card.getBoundingClientRect();const x=(event.clientX-box.left)/box.width-.5;const y=(event.clientY-box.top)/box.height-.5;card.style.transform=`perspective(1100px) rotateY(${x*3}deg) rotateX(${-y*3}deg)`});
      card.addEventListener('pointerleave',()=>{card.style.transform=''});
    });
  }
});

(() => {
  const root=document.documentElement;
  const theme=document.getElementById('theme');
  const saved=localStorage.getItem('robonovosti-theme');
  if(saved==='dark'||saved==='light') root.dataset.theme=saved;
  theme.addEventListener('click',()=>{const next=root.dataset.theme==='dark'?'light':'dark';root.dataset.theme=next;localStorage.setItem('robonovosti-theme',next)});
  const articles=[...(window.ROBONOVOSTI_ARTICLES||[])].sort((a,b)=>b.date.localeCompare(a.date));
  const topics=[...new Set(articles.map(a=>a.category))];
  const topicBox=document.getElementById('topics'),grid=document.getElementById('articles'),featured=document.getElementById('featured'),search=document.getElementById('search'),empty=document.getElementById('empty');
  let active='Все темы';
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function bodyBlock(a){const sources=(a.sources||[]).map(s=>'<li><a href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.title||s.url)+'</a></li>').join('');return '<div class="body">'+esc(a.body).replace(/\n/g,'<br>')+(sources?'<h4>Источники</h4><ul>'+sources+'</ul>':'')+'</div>'}
  function topicButton(name){const b=document.createElement('button');b.className='topic'+(active===name?' active':'');b.type='button';b.textContent=name;b.addEventListener('click',()=>{active=name;render()});topicBox.append(b)}
  function render(){
    topicBox.replaceChildren();topicButton('Все темы');topics.forEach(topicButton);
    const q=search.value.trim().toLocaleLowerCase('ru');
    const shown=articles.filter(a=>(active==='Все темы'||a.category===active)&&[a.title,a.summary,a.body,a.category].join(' ').toLocaleLowerCase('ru').includes(q));
    const hero=shown.find(a=>a.featured);
    featured.innerHTML=hero?'<article class="feature-card"><div class="feature-art" aria-hidden="true">РН</div><div class="feature-copy"><div class="meta">'+esc(hero.category)+' · '+esc(hero.dateLabel)+'</div><h3>'+esc(hero.title)+'</h3><p>'+esc(hero.summary)+'</p><details><summary>Читать материал</summary>'+bodyBlock(hero)+'</details></div></article>':'';
    grid.innerHTML=shown.filter(a=>a!==hero).map(card).join('');
    empty.hidden=shown.length>0;
  }
  function card(a){return '<article class="article" id="article-'+esc(a.id)+'"><div class="meta">'+esc(a.category)+' · '+esc(a.dateLabel)+'</div><h3>'+esc(a.title)+'</h3><p>'+esc(a.summary)+'</p><details><summary>Читать материал</summary>'+bodyBlock(a)+'</details></article>'}
  search.addEventListener('input',render);
  document.getElementById('all-filter').addEventListener('click',()=>{active='Все темы';render()});
  render();
})();
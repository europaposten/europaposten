(function(){var f=document.getElementById('soeg-form');if(!f)return;var q=document.getElementById('soeg-q'),st=document.getElementById('soeg-status'),out=document.getElementById('soeg-resultater'),idx=null;
function norm(s){return (s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');}
function esc(s){var d=document.createElement('div');d.textContent=s||'';return d.innerHTML;}
function run(){var term=norm(q.value.trim());if(!idx||!term){out.innerHTML='';st.textContent='';return;}
var hits=idx.filter(function(a){return norm(a.t+' '+a.s+' '+a.e+' '+a.k).indexOf(term)>-1;}).slice(0,50);
st.textContent=hits.length?hits.length+' '+f.dataset.results:f.dataset.noResults;
out.innerHTML=hits.map(function(a){return '<article class="card"><h3><a href="'+a.u+'">'+esc(a.t)+'</a></h3><p>'+esc(a.s)+'</p><p class="meta">'+esc(a.d)+'</p></article>';}).join('');}
f.addEventListener('submit',function(e){e.preventDefault();history.replaceState(null,'','?q='+encodeURIComponent(q.value));run();});
q.addEventListener('input',run);
var p=new URLSearchParams(location.search).get('q');if(p)q.value=p;
fetch(f.dataset.index).then(function(r){return r.json();}).then(function(d){idx=d;run();});})();

(function(){var bar=document.querySelector('.article-tools');if(!bar)return;var st=bar.querySelector('.tool-status');
bar.querySelector('[data-share]').addEventListener('click',function(){var data={title:document.title,url:location.href};
if(navigator.share){navigator.share(data).catch(function(){});}
else if(navigator.clipboard){navigator.clipboard.writeText(location.href).then(function(){st.textContent=bar.dataset.copiedLabel;});}});
var btn=bar.querySelector('[data-read-aloud]');
if(!('speechSynthesis' in window)){btn.hidden=true;return;}
btn.addEventListener('click',function(){
if(speechSynthesis.speaking){speechSynthesis.cancel();btn.textContent=bar.dataset.readLabel;return;}
var body=document.querySelector('.story-body');var text=(document.querySelector('h1')?document.querySelector('h1').innerText+'. ':'')+(body?body.innerText:'');
var u=new SpeechSynthesisUtterance(text);u.lang=(bar.dataset.lang||document.documentElement.lang||"").replace("_","-");
u.onend=u.onerror=function(){btn.textContent=bar.dataset.readLabel;};
btn.textContent=bar.dataset.stopLabel;speechSynthesis.speak(u);});})();

(() => {
  const slider=document.getElementById('cap-input');
  if(slider){document.documentElement.classList.add('js-ready');const update=()=>{const cap=Number(slider.value)*1e6;document.getElementById('cap-output').textContent=Number(slider.value).toFixed(1)+'M ADA';document.querySelectorAll('[data-share]').forEach(el=>el.textContent=Math.round(cap*Number(el.dataset.share)/100).toLocaleString('en-GB')+' ADA');};slider.addEventListener('input',update);document.getElementById('reset-cap').addEventListener('click',()=>{slider.value='5';update()});update();}
  const links=[...document.querySelectorAll('.toc nav a')]; const sections=links.map(a=>document.getElementById(a.hash.slice(1))).filter(Boolean);
  function highlight(){let current=sections[0];for(const s of sections){if(s.getBoundingClientRect().top<120)current=s;}links.forEach(a=>{if(current&&a.hash==='#'+current.id)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');});}
  document.addEventListener('scroll',highlight,{passive:true});highlight();
})();
;(() => {
const $=id=>document.getElementById(id), fmt=x=>`${Number(x).toFixed(1)}M ADA`, gap=x=>x<0?`Shortfall ${fmt(-x)}`:`Remaining ${fmt(x)}`;
if($('budget-data')){
 const data=JSON.parse($('budget-data').textContent);
 const update=()=>{const r=data.find(x=>x.price===Number($('budget-price').value)&&x.allowance===Number($('budget-allowance').value));if(!r)return;
 $('budget-range').textContent=`${r.low.toFixed(1)}–${r.high.toFixed(1)}M ADA`;$('budget-low').textContent=fmt(r.low);$('budget-high').textContent=fmt(r.high);$('budget-low-bar').style.width=`${r.low/650*100}%`;$('budget-high-bar').style.width=`${r.high/650*100}%`;$('budget-low-bar').classList.toggle('over',r.low>500);$('budget-high-bar').classList.toggle('over',r.high>500);$('budget-gap').textContent=`Lower estimate: ${gap(500-r.low)}. Higher estimate: ${gap(500-r.high)}.`;};
 for(const id of ['budget-price','budget-allowance'])$(id).addEventListener('change',update);$('budget-reset').addEventListener('click',()=>{$('budget-price').value='0.125';$('budget-allowance').value='25';update()});update();document.documentElement.classList.add('js-ready');
}
if($('aff-data')){
 const data=JSON.parse($('aff-data').textContent);const update=()=>{const r=data.find(x=>x.price_usd===Number($('aff-price').value)&&x.assumed_reduction_vs_2030_cost_proxy===Number($('aff-cut').value)&&x.illustrative_total_m===Number($('aff-total').value));if(!r)return;
 $('aff-essential').textContent=fmt(r.costed_essential_annual_service_m);$('aff-remaining').textContent=gap(r.remaining_after_essential_sample_m);$('aff-slice').textContent=fmt(r.continuity_slice_m);$('aff-gap').textContent=r.protected_slice_gap_m>0?fmt(r.protected_slice_gap_m):`No excess (${fmt(-r.protected_slice_gap_m)} below share)`;$('aff-income').textContent=fmt(r.income_m);};
 for(const id of ['aff-price','aff-cut','aff-total'])$(id).addEventListener('change',update);$('aff-reset').addEventListener('click',()=>{$('aff-price').value='0.125';$('aff-cut').value='0';$('aff-total').value='300';update()});update();document.documentElement.classList.add('js-ready');
}
})();

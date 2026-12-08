/* Stored research results only: there is no training or prediction endpoint. */
'use strict';
const $=id=>document.getElementById(id);
const state={grid:'',offset:0,key:null,request:0};
const provinceNames={Antalya:'Antalya',Izmir:'İzmir',Mersin:'Mersin',Mugla:'Muğla','Antalya|Mugla':'Antalya / Muğla sınırı',not_in_original_package_area_mapping:'İl bilgisi eşleşmemiş'};
const cohortNames={four_province:'Dört il kayıtları',separate_Mersin:'Ayrı Mersin incelemesi'};
const labels={temperature_mean_c:'Ortalama sıcaklık',temperature_min_c:'En düşük sıcaklık',temperature_max_c:'En yüksek sıcaklık',dewpoint_mean_c:'Çiy noktası sıcaklığı',wind_speed_mean_ms:'Ortalama rüzgâr hızı',wind_speed_max_ms:'En yüksek rüzgâr hızı',soil_water_layer_1_mean:'Toprağın su oranı',rain_24h_nonnegative_mm:'Son 24 saat yağış',rain_72h_nonnegative_mm:'Son 3 gün yağış',rain_168h_nonnegative_mm:'Son 7 gün yağış',rain_336h_nonnegative_mm:'Son 14 gün yağış',forest_fraction:'Orman oranı',shrub_fraction:'Çalılık oranı',herbaceous_fraction:'Otsu bitki oranı',agriculture_fraction:'Tarım alanı oranı',urban_fraction:'Yerleşim alanı oranı',water_fraction:'Su alanı oranı',natural_vegetation_fraction:'Doğal bitki örtüsü oranı',elevation_mean_m:'Ortalama yükseklik',elevation_std_m:'Yükseklik değişkenliği',slope_mean_deg:'Ortalama eğim',northness_mean:'Yamaçların kuzeye dönüklüğü',eastness_mean:'Yamaçların doğuya dönüklüğü',vegetation_30d_ndvi_median_mean:'Bitki yeşilliği indeksi (son 30 gün)',vegetation_30d_ndmi_median_mean:'Bitki nemi indeksi (son 30 gün)',vegetation_60d_ndvi_median_mean:'Bitki yeşilliği indeksi (son 60 gün)',vegetation_60d_ndmi_median_mean:'Bitki nemi indeksi (son 60 gün)'};
const units={degC:'°C',degree:'derece',area_fraction:'%',volume_fraction:'%',dimensionless:'',m:'m','m/s':'m/s',mm:'mm'};
let meta,map,currentRows=[];
const format=v=>v===null||v===undefined?'Eksik':typeof v==='number'?v.toLocaleString('tr-TR',{maximumFractionDigits:4}):String(v);
function option(select,value,text){const o=document.createElement('option');o.value=value;o.textContent=text;select.append(o);}
function status(text,error=false){$('status').textContent=text;$('status').className=error?'error':'';}
async function get(path){const response=await fetch(path);const data=await response.json();if(!response.ok)throw new Error(data.error||'Veri okunamadı.');return data;}
function query(grid=''){return new URLSearchParams({cohort:$('cohort').value,scenario:$('scenario').value,province:$('province').value,date:$('date').value,grid,limit:'50',offset:String(grid===state.grid?state.offset:0)});}
function pair(host,label,value){const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=label;dd.textContent=value;host.append(dt,dd);}
async function detail(row){
 state.key=row.cell_day_id;
 const data=await get('/api/cell-day?'+new URLSearchParams({key:row.cell_day_id}));
 if(state.key!==row.cell_day_id)return;
 const host=$('detail');host.replaceChildren();const h=document.createElement('h2');h.textContent='Seçilen bölge ve gün';host.append(h);const dl=document.createElement('dl');
 pair(dl,'Bölge',row.grid_id);pair(dl,'Tarih',row.date);pair(dl,'Kayıtlı model puanı',row.primary_score===null?'Hesaplanmadı':format(row.primary_score));pair(dl,'Veri desteği',row.primary_eligible?'Ana kalite koşulunu karşılıyor':'Puanlama için yeterli destek yok');host.append(dl);
 if(!data.features){const p=document.createElement('p');p.textContent='Bu gün ayrı inceleme takviminde bulunuyor; ortak çalışma tablosunda özellik kaydı yok.';host.append(p);return;}
 const h3=document.createElement('h3');h3.textContent='Bu günün verileri';host.append(h3);const values=document.createElement('dl');
 for(const f of meta.dictionary){const percent=['area_fraction','volume_fraction'].includes(f.unit),unit=units[f.unit]??f.unit;const raw=data.features[f.name],value=raw===null?null:percent?raw*100:raw;pair(values,(labels[f.name]||f.meaning_tr)+(unit?' ('+unit+')':''),format(value));}host.append(values);
}
function renderRows(data){currentRows=data.rows;const host=$('rows');host.replaceChildren();for(const row of data.rows){const tr=document.createElement('tr');if(row.cell_day_id===state.key)tr.className='active';for(const text of [row.date,provinceNames[row.province]||row.province,row.grid_id,row.primary_score===null?'Hesaplanmadı':format(row.primary_score)]){const td=document.createElement('td');td.textContent=text;tr.append(td);}const td=document.createElement('td'),b=document.createElement('button');b.className='row-button';b.textContent='Ayrıntıları aç';b.addEventListener('click',()=>detail(row).catch(e=>status(e.message,true)));td.append(b);tr.append(td);host.append(tr);}
 if(!data.rows.length){const tr=document.createElement('tr'),td=document.createElement('td');td.colSpan=5;td.textContent='Bu seçimde kayıt bulunmuyor.';tr.append(td);host.append(tr);}
 $('page-info').textContent=data.total?`${data.offset+1}–${data.offset+data.rows.length} / ${data.total}`:'0 kayıt';$('previous').disabled=state.offset===0;$('next').disabled=state.offset+50>=data.total;
 $('records-title').textContent=state.grid?'Seçili bölgenin kayıtları':'Kayıtlar';
}
async function load(){
 const token=++state.request;status('Kayıtlar yükleniyor…');
 const base=await get('/api/scores?'+query());if(token!==state.request)return;
 let data=base;if(state.grid)data=await get('/api/scores?'+query(state.grid));if(token!==state.request)return;
 $('row-count').textContent=format(base.total);$('score-count').textContent=format(base.score_available);
 const result=map.draw(Object.keys(base.grid_counts).map(grid=>({grid})),state.grid?{grid:state.grid}:null);
 $('cell-count').textContent=format(result.mapped);$('map-note').textContent=result.missing?`${result.missing} bölgenin şekli bu harita paketinde yok.`:'Gösterilen bölgeler filtreye uyan kayıtları içeriyor.';
 renderRows(data);status(`${base.total.toLocaleString('tr-TR')} kayıt bulundu.`);
 if(state.grid&&data.rows.length)await detail(data.rows[0]);
}
function resetDetail(){state.key=null;$('detail').replaceChildren();const h=document.createElement('h2'),p=document.createElement('p');h.textContent='Bölge bilgileri';p.textContent='Haritada bir bölge seç; listeden bir günün ayrıntısını açabilirsin.';$('detail').append(h,p);}
async function init(){
 meta=await get('/api/meta');
 meta.cohorts.forEach(c=>option($('cohort'),c,cohortNames[c]||c));$('cohort').value='four_province';
 option($('province'),'','Tüm iller');meta.provinces.forEach(p=>option($('province'),p,provinceNames[p]||p));
 option($('date'),'','Tüm kayıtlı tarihler');meta.dates.forEach(d=>option($('date'),d,d));
 meta.scenarios.forEach(s=>option($('scenario'),s,s.replace('d','').replace('m_t',' m / ').replace('h',' saat')));$('scenario').value='d1000m_t24h';
 $('version').textContent='Kaynak kimliği: '+meta.source_receipt_sha256;
 map=ResearchMap.create($('map'),RESEARCH_GEOGRAPHY,id=>{state.grid=id;state.offset=0;load().catch(e=>status(e.message,true));});
 $('filters').addEventListener('submit',e=>e.preventDefault());
 for(const id of ['cohort','province','date','scenario'])$(id).addEventListener('change',()=>{state.grid='';state.offset=0;resetDetail();load().catch(e=>status(e.message,true));});
 $('reset').addEventListener('click',()=>{$('cohort').value='four_province';$('province').value='';$('date').value='';$('scenario').value='d1000m_t24h';state.grid='';state.offset=0;resetDetail();load().catch(e=>status(e.message,true));});
 $('clear-cell').addEventListener('click',()=>{state.grid='';state.offset=0;resetDetail();load().catch(e=>status(e.message,true));});
 $('overview').addEventListener('click',()=>map.overview());$('focus').addEventListener('click',()=>map.focus());
 $('previous').addEventListener('click',()=>{state.offset=Math.max(0,state.offset-50);load().catch(e=>status(e.message,true));});
 $('next').addEventListener('click',()=>{state.offset+=50;load().catch(e=>status(e.message,true));});
 await load();
}
init().catch(e=>status(e.message,true));

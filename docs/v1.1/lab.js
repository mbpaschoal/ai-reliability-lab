'use strict';
const $ = s => document.querySelector(s);
const repo = 'https://github.com/mbpaschoal/ai-reliability-lab';
let en = location.hash === '#en', home = true;
const t = (pt, english) => en ? english : pt;
const fresh = () => ({candidate:'B', role:'reviewer', ids:[], selected:'T07',
  correction:null, decision:null, events:[], active:'A', paused:false});
let state = fresh();
const button = (id, text, cls='', extra='') =>
  `<button id="${id}" class="${cls}" ${extra}>${text}</button>`;
const toggle = (id,text,on) => button(id,text,'',`aria-pressed="${on}"`);
const rows = () => fixture.rows.filter(r=>state.ids.includes(r.id));
const complete = () => rows().length === 10 && new Set(state.ids).size === 10;
const label = v => v===true?t('Urgente','Urgent'):v===false?t('Rotina','Routine'):'—';
const fail = (r,v) => ['urgent','action','quote'].filter(k =>
  r[v]?.[k]!==r.gold[k] || (k==='quote' && (!r[v].quote || !r.text.includes(r[v].quote))));
function score(v) {
  const list=rows(), n=list.length, positives=list.filter(r=>r.gold.urgent);
  const missed=positives.filter(r=>r[v]?.urgent!==true).map(r=>r.id);
  const errors={};
  for(const k of ['urgent','action','quote']) errors[k]=list.filter(r=>fail(r,v).includes(k)).map(r=>r.id);
  const total=Object.values(errors).flat().length;
  return {n,errors,missed,correct:3*n-total,positives:positives.length,
    detected:positives.length-missed.length,alerts:list.filter(r=>r[v]?.urgent===true).length,
    cents:fixture.cents[v]*n,eligible:complete() && positives.length>0 && total===0};
}
function cover(){
  const colors=['#eb215c','#fc7115','#ffbb05','#03a366','#1665dc','#8037cd'];
  return `<div class="hero"><div><p class="eyebrow">${t('Avaliação antes da implantação','Pre-release evaluation')}</p>
  <h1 tabindex="-1">${t('Vale trocar de versão','Should you switch versions')}<span>?</span></h1>
  <p>${t('Equipes de produto e risco podem usar o laboratório para comparar versões que extraem informações de pedidos jurídicos. Testar antes da troca ajuda a evitar que uma atualização mais barata deixe uma urgência sem alerta.','Product and risk teams can use this lab to compare versions that extract information from legal requests. Testing before release helps catch cases where a cheaper update misses an urgent request.')}</p>
  <p>${t('Se T07 entrar na fila de rotina, a equipe pode perder o prazo das 17h. Confira a fonte e decida se aprova a troca.','If T07 goes into the routine queue, the team could miss the 5 p.m. deadline. Check the source and decide whether to approve the change.')}</p>
  <div class="row">${button('start',state.ids.length?t('Voltar ao lote','Return to batch'):t('Comparar versões','Compare versions'),'primary')}${button('example',t('Investigar T07','Inspect T07'))}</div></div>
  <div class="sheet"><div class="eyebrow">T07 · ${t('Trecho do pedido','Request excerpt')}</div>
  <blockquote lang="pt-BR">“O prazo vence <mark>hoje às 17h.</mark>”</blockquote>
  ${en?'<p>The deadline is today at 5 p.m.</p>':''}
  <svg viewBox="0 0 400 114" aria-hidden="true">${colors.map((c,i)=>`<path d="M0 ${40+i*10} H120 C180 ${40+i*10} 194 ${6+i*10} 240 ${6+i*10} S300 ${57+i*10} 348 ${57+i*10} H400" stroke="${c}" stroke-width="10" fill="none"/>`).join('')}</svg>
  <table class="sample"><caption>${t('10 pedidos fictícios · 2 urgentes','10 fictional requests · 2 urgent')}</caption>
  <thead><tr><th scope="col">${t('Resultado','Result')}</th><th scope="col">A</th><th scope="col">B</th></tr></thead>
  <tbody><tr><th scope="row">T07</th><td>${t('Urgente','Urgent')}</td><td><mark>${t('Rotina','Routine')}</mark></td></tr>
  <tr><th scope="row">${t('Classificações corretas','Correct classifications')}</th><td>8/10</td><td>9/10</td></tr>
  <tr><th scope="row">${t('Urgências detectadas','Urgent requests caught')}</th><td>2/2</td><td><strong>1/2</strong></td></tr></tbody></table>
  <p class="note">${t('Custo hipotético por pedido · A R$ 0,10 · B R$ 0,04','Assumed cost per request · A BRL 0.10 · B BRL 0.04')}</p></div></div>
  <div class="grid"><div class="panel"><h3>${t('Simule uma interrupção','Simulate an outage')}</h3><p>${t('Pare após cinco pedidos e confira se a retomada preserva os dez IDs. Reinicia o lote.','Pause after five requests and check all ten IDs after recovery. Starts a new batch.')}</p>${button('outage',t('Testar retomada','Test recovery'))}</div>
  <div class="panel"><h3>${t('E se a regra reconhecer o prazo?','What if the rule detects the deadline?')}</h3><p>${t('Abra um novo lote com C. Examine a fonte antes de decidir se vale ampliar o piloto.','Start a new batch with C. Check the source before deciding whether to expand.')}</p>${button('success',t('Ver versão C','View version C'))}</div></div>`;
}
function card(v){
  const s=score(v), hits=s.n-s.errors.urgent.length;
  return `<div class="panel"><h3>${v} · ${v==='A'?t('Referência','Reference'):t('Candidata','Candidate')}</h3>
  <div class="big">${hits}/${s.n}</div>${t('classificações corretas','correct classifications')}
  <p><strong>${s.positives?s.detected+'/'+s.positives:'—'} ${t('urgências detectadas','urgent requests caught')}</strong><br>
  ${t('Alertas corretos','Correct alerts')} · ${s.alerts?s.detected+'/'+s.alerts:'—'}<br>
  ${t('Campos corretos','Correct fields')} · ${s.correct}/${s.n*3}<br>
  ${t('Custo hipotético do lote','Assumed batch cost')} · R$ ${(s.cents/100).toFixed(2)}</p>
  <b>${t('Erros por campo','Errors by field')} · n = ${s.n}</b><br>
  ${t('Urgência','Urgency')} ${s.errors.urgent.length} · ${t('Ação','Action')} ${s.errors.action.length} · ${t('Citação','Quote')} ${s.errors.quote.length}</div>`;
}
function source(){
  const v=state.candidate, r=rows().find(x=>x.id===state.selected)||rows()[0];
  const q=r.gold.quote;
  return `<section class="split"><div><label>${t('Pedido sintético','Synthetic request')}
  <select id="case">${rows().map(x=>`<option value="${x.id}" ${r===x?'selected':''}>${x.id} · ${label(x.gold.urgent)}${fail(x,v).length?' ⚠ '+t('Divergência','Mismatch'):''}</option>`).join('')}</select></label>
  <blockquote lang="pt-BR">${r.text.slice(0,-q.length)} <mark>${q}</mark></blockquote>
  ${en?'<p>'+translations[r.id]+'</p>':''}
  <small>${t('O destaque mostra a frase do gabarito independente.','The highlight shows the independently labelled evidence.')}</small></div>
  <div><h3>${t('Conferência','Source check')} · ${r.id}</h3><table><thead><tr><th>${t('Origem','Source')}</th><th>${t('Urgência','Urgency')}</th><th>${t('Ação','Action')}</th></tr></thead><tbody>
  ${['gold','A',v].map(k=>`<tr><th>${k==='gold'?t('Gabarito','Key'):k}</th><td>${label(r[k].urgent)}</td><td lang="pt-BR">${r[k].action}</td></tr>`).join('')}</tbody></table>
  <p>${t('Citação exata em ambas as versões.','Both versions quote the highlighted sentence exactly.')}</p>
  ${r.id==='T07'&&v==='B'?state.correction?`<p class="warn">${t('Fila corrigida de rotina para urgente. B continua bloqueada.','Queue corrected from routine to urgent. B remains blocked.')}</p>`:state.role==='reviewer'?`<p>${t('Motivo da correção · o prazo vence hoje.','Reason for correction · the deadline is today.')}</p>${button('fix',t('Marcar T07 como urgente','Flag T07 as urgent'),'primary')}`:t('Volte ao papel de avaliador para corrigir a fila.','Switch to reviewer to correct the queue.'):''}</div></section>`;
}
const translations={T01:'The copy is for a quarterly meeting.',T02:'The request is not urgent.',T03:'Blocking access is urgent.',T04:'Review is scheduled for next month.',T05:'Verification is in the next cycle.',T06:'No immediate block is required.',T07:'The deadline is today at 5 p.m.',T08:'Removal is monthly maintenance.',T09:'We can wait for the next round.',T10:'The report is for the annual inventory.'};
function allowed(){
  const e=economy.snapshot();
  return score(state.candidate).eligible && e.valid && e.net>0;
}
function decision(){
  const reviewer=state.role==='reviewer';
  const desc={expand:t('Piloto ampliado na simulação.','Simulation expanded.'),return:t('Devolvida para correção. Mantenha A e teste uma nova regra.','Returned for revision. Keep A and test a new rule.'),stop:t('Piloto interrompido. Volte à fila manual.','Pilot stopped. Resume manual review.')};
  return `<p>${!score(state.candidate).eligible?t('Expansão bloqueada. Uma urgência perdida exige nova versão e novo teste, mesmo com saldo positivo.','Expansion blocked. A missed urgent request requires a new version and a retest, even with a positive balance.'):!allowed()?t('Para expandir, confira as premissas e obtenha saldo positivo.','Check inputs. Expansion requires a positive balance.'):t('Sem erros neste lote e com saldo positivo. A decisão cabe ao aprovador.','No errors in this batch and a positive balance. The approver decides.')}</p>
  ${reviewer?button('handoff',t('Assumir como aprovador','Switch to approver'),'primary'):`<div class="row">${button('expand',t('Expandir piloto','Expand pilot'),'primary',allowed()?'':'disabled')}${button('return',t('Devolver para correção','Return for revision'))}${button('stop',t('Interromper piloto','Stop pilot'))}</div>`}
  ${state.decision?`<p class="warn">${desc[state.decision]} · ${t('Em uso','Active')} ${state.active}</p>`:''}`;
}
function workspace(){
  const v=state.candidate, reviewer=state.role==='reviewer', n=rows().length;
  return `<section><p class="eyebrow">${t('Avaliação pareada · reserva T','Paired evaluation · holdout T')}</p>
  <h2 tabindex="-1">${t('Qual versão deve seguir?','Which version should move forward?')}</h2>
  <div class="row">${toggle('reviewer',t('Avaliador','Reviewer'),reviewer)}${toggle('approver',t('Aprovador','Approver'),!reviewer)}
  ${reviewer?button('switch',t('Novo lote com ','New batch with ')+(v==='B'?'C':'B')):''}</div>
  <p class="muted">${t('Papéis fictícios, sem autenticação. O avaliador processa e corrige. O aprovador decide.','Simulated roles without sign-in. The reviewer processes and corrects requests. The approver decides.')}</p>
  <div class="strip"></div></section>
  <section><h3>${n}/10 · ${10-n} ${t('pendentes','pending')} · A × ${v}</h3>
  <p>${state.ids.join(' · ')}</p>
  <div class="row">${reviewer?state.paused?button('resume',t('Retomar lote','Resume batch'),'primary'):button('retry',t('Reenviar lote','Resubmit batch'))+button('pause',t('Simular falha após 5 em novo lote','Simulate failure after 5 in new batch')):state.paused?t('O avaliador precisa retomar o lote.','The reviewer must resume the batch.') :''}</div></section>
  <div class="grid">${card('A')}${card(v)}</div>
  <p class="warn">${state.paused?t('Avaliação parcial. Retome para decidir.','Partial results. Resume before deciding.'):v==='B'?t('B corrige dois alertas indevidos (T02 e T06), mas perde T07. A expansão está bloqueada.','B fixes two false alarms (T02 and T06) but misses T07. Expansion is blocked.'):t('C reconhece as duas negações e mantém o prazo de hoje. Confira T07.','C handles both negations and keeps today’s deadline. Check T07.')}</p>
  ${source()}
  <details><summary>${t('Como comparar os resultados','How to read the results')}</summary>
  <p>${t('A procura palavras de urgência ou “hoje”. B considera negações e ignora “hoje”. C combina os dois sinais. Uma urgência muda a taxa de detecção em 50 pontos percentuais. Sem positivos, a taxa fica indisponível.','A flags urgent terms or “today”. B handles negation but ignores “today”. C combines both signals. One urgent request moves detection by 50 percentage points. Detection is undefined without positives.')}</p>
  <p>${t('O navegador recalcula os indicadores com saídas fixas de regras Python v1. Sem IA real. A, B e C custariam 10, 4 e 8 centavos por pedido nesta hipótese. Tempo mediano local de dez pedidos em 100 repetições','The browser recalculates metrics from fixed Python v1 rule outputs. No AI model runs. Assumed costs per request are 10, 4 and 8 BRL cents. Median local time per ten requests over 100 runs')} · A 10.71 µs · B 11.02 µs · C 11.04 µs.</p></details>
  ${complete()?economy.render(en)+`<section class="panel dark"><h2>${t('Decisão humana','Human decision')}</h2><div id="decision">${decision()}</div></section>
  <div class="row">${button('export',t('Exportar resumo JSON','Export JSON summary'),'primary')}${button('reset2',t('Reiniciar','Reset'))}</div>`:''}`;
}
function draw(focus){
  document.documentElement.lang=en?'en':'pt-BR';
  $('header').innerHTML=`<div class="brand"><img src="mark.svg" alt=""> AI Reliability Lab</div><nav>${toggle('home',t('Início','Home'),home)}${toggle('work',t('Avaliação','Evaluation'),!home)}${button('lang',en?'PT':'EN')}${button('reset',t('Reiniciar','Reset'))}</nav>`;
  $('main').innerHTML=`<p class="eyebrow">${t('Simulação · regras fixas, sem IA real · v1.1','Simulation · fixed rules, no live AI · v1.1')}</p>`+(home?cover():workspace());
  $('footer').innerHTML=`<p>Beatriz Paschoal · ${t('Dados fictícios · implementação com Codex','Synthetic data · built with Codex')}</p>
  <p>${t('As entradas ficam nesta aba até reiniciar ou recarregar. O GitHub Pages pode registrar o IP da visita. O motor Python e o Streamlit exigem instalação local.','Inputs stay in this tab until reset or reload. GitHub Pages may log your IP. Python and Streamlit require local installation.')}</p>
  <nav><a href="../v1/${en?'#en':''}">v1.0</a><a href="${repo}">${t('Código','Code')}</a><a href="${repo}/blob/main/METHOD.md">${t('Método e privacidade','Method and privacy')}</a><a href="${repo}/blob/main/README${en?'':'.pt-BR'}.md">${t('Instalação','Installation')}</a><a href="${repo}/blob/main/CREDITS.md">${t('Créditos','Credits')}</a><a href="${repo}/tree/d61dbea736c5168573b3ae79adf50a7eb7ba81b6">${t('Proposta inicial','Original proposal')}</a></nav>`;
  if(focus) ($(focus)||$('main [tabindex]')).focus();
}
function processBatch(limit){
  state.ids=[...new Set([...state.ids,...fixture.rows.slice(0,limit).map(r=>r.id)])];
  state.paused=!complete();
  state.events.push({action:state.paused?'interrupted':'reconciled',count:state.ids.length});
}
function download(){
  const e=economy.snapshot();
  if(!e.valid) return false;
  const output={simulation:true,version:'1.1.0',...state,rows:rows(),reference:score('A'),
    result:score(state.candidate),economy:e,limits:'Synthetic holdout, frozen rules, BRL assumptions, no live AI or real approval'};
  const url=URL.createObjectURL(new Blob([JSON.stringify(output,null,2)],{type:'application/json'}));
  const link=document.createElement('a');
  link.download='lab-v1.json'; link.href=url; link.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
  return true;
}
function announce(msg=''){
  $('#notice').textContent=msg;
}
document.addEventListener('input',e=>{
  if(!economy.update(e.target))return;
  if(state.decision){
    state.events.push({action:'decision-invalidated'});
    state.decision=null;state.active='A';
    announce(t('Premissas alteradas. Decida novamente.','Assumptions changed. Decide again.'));
  }
  $('#decision').innerHTML=decision();
});
document.addEventListener('change',e=>{
  if(e.target.id==='case'){state.selected=e.target.value;draw('#case');}
});
document.addEventListener('click',e=>{
  const id=e.target.closest('button')?.id;
  if(!id)return;
  let focus='#'+id, msg='';
  const reviewer=state.role==='reviewer';
  if(id==='lang'){en=!en;history.replaceState(null,'',en?'#en':'#pt');}
  else if(id==='home'){home=true;focus='h1';}
  else if(['reset','reset2'].includes(id)){home=true;state=fresh();economy.reset();focus='h1';}
  else if(['start','work','outage','success','example','switch','pause'].includes(id)){
    if(['switch','pause'].includes(id)&&!reviewer)return;
    home=false;
    if(!['start','work'].includes(id)){
      const old=state.candidate;
      state=fresh();
      if(id==='success'||(id==='switch'&&old==='B')||(id==='pause'&&old==='C'))state.candidate='C';
    }
    if(!state.ids.length)processBatch(['outage','pause'].includes(id)?5:10);
    focus=id==='example'?'#case':'main h2';
    if(state.paused)msg=t('Falha simulada após T05. Cinco pedidos aguardam processamento.','Simulated failure after T05. Five requests still pending.');
  }else if(['reviewer','approver','handoff'].includes(id)){
    state.role=id==='reviewer'?'reviewer':'approver';
    if(id==='handoff')focus='#return';
  }else if(['resume','retry'].includes(id)&&reviewer){
    processBatch(10);focus='#retry';
    msg=t('Dez pedidos reconciliados. Nenhum ID duplicado.','Ten requests reconciled. No duplicate IDs.');
  }else if(id==='fix'&&reviewer&&complete()&&state.selected==='T07'&&state.candidate==='B'){
    state.correction={id:'T07',before:false,after:true,reason:rows().find(r=>r.id==='T07').gold.quote};
    state.events.push({action:'correct-queue',role:state.role});
    focus='#case';msg=t('T07 corrigido na fila. B segue bloqueada.','T07 corrected in queue. B remains blocked.');
  }else if(['expand','return','stop'].includes(id)&&!reviewer&&complete()){
    if(id==='expand'&&!allowed())return;
    state.decision=id;state.active=id==='expand'?state.candidate:id==='stop'?'manual':'A';
    state.events.push({action:id,role:state.role,active:state.active});
    msg=t('Decisão registrada nesta aba.','Decision recorded in this tab.');
  }else if(id==='export'){
    const ok=download();
    announce(ok?t('Resumo gerado.','Summary generated.'):t('Revise os valores antes de exportar.','Check values before exporting.'));
    if(!ok)$('[aria-invalid=true]')?.focus();
    return;
  }else return;
  draw(focus);announce(msg);
});
draw();

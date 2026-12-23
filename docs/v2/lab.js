'use strict';
const $=s=>document.querySelector(s);
const repo='https://github.com/mbpaschoal/ai-reliability-lab';
const code=repo+'/blob/v2.0.0/';
const {report:r,cases:cases}=labData;
const modelArms=['2B','4B','9B'];
const groups=[modelArms,['generic','structured','4B','validated'],['4B','v2'],modelArms];
let en=location.hash==='#en', home=true;
const t=(pt,english)=>en?english:pt;
const clean=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const btn=(id,label,cls='',args='')=>`<button id="${id}" class="${cls}" ${args}>${label}</button>`;
const toggle=(id,label,active)=>btn(id,label,'',`aria-pressed="${active}"`);
const fresh=()=>({tab:0,arm:'4B',role:'reviewer',ids:[],events:[],selected:null,decision:null,corrections:{},control:false});
let s=fresh();
const names=()=>[t('Portabilidade','Portability'),t('Instruções','Instructions'),t('Mudança de política','Policy update'),t('Troca de modelo','Model change')];
const armName=k=>({control:t('Controle fictício','Fictional control'),generic:t('Genérica','Generic'),structured:t('Estruturada','Structured'),validated:t('Com validação','Post-check'),v2:t('Completa v2','Full v2'),'4B':s.tab===1||s.tab===2?t('Completa v1','Full v1'):'4B'})[k]||k;
const priority=k=>({U:t('Urgente','Urgent'),N:t('Rotina','Routine'),R:t('Revisão humana','Human review')})[k]||'—';
const kind=k=>k==='A'?t('Acesso','Access'):t('Cópia','Copy');
const rule=k=>({today:t('Vence hoje','Due today'),tomorrow:t('Vence amanhã','Due tomorrow'),routine:t('Rotina','Routine'),missing:t('Evidência ausente','Missing evidence'),conflict:t('Conflito','Conflict'),exception:t('Exceção','Exception')})[k];
const target=(c,k)=>c.kind+c[k==='v2'?'v2':'v1']+c.line;
const actual=(c,k,rep=0)=>s.control?target(c,k):c.pred[k][rep];
const current=()=>cases.filter(c=>s.ids.includes(c.id));
const full=()=>s.ids.length===cases.length && new Set(s.ids).size===cases.length;
const critical=(c,k,j=0)=>target(c,k)[1]!=='N'&&actual(c,k,j)?.[1]!==target(c,k)[1];
function metrics(k){
 const list=current(), n=list.length, count=f=>list.filter(f).length;
 return {n,all:count(c=>actual(c,k)===target(c,k)),
  fields:[0,1,2].map(j=>count(c=>actual(c,k)?.[j]===target(c,k)[j])),
  missed:count(c=>critical(c,k)),criticalN:count(c=>target(c,k)[1]!=='N'),
  abstain:count(c=>!actual(c,k)),stable:count(c=>!!actual(c,k)&&[1,2].every(j=>actual(c,k,j)===actual(c,k))),
  blocked:count(c=>[0,1,2].some(j=>critical(c,k,j)||!actual(c,k,j)))};
}
function firstError(k){
 const list=current();
 return (list.find(c=>critical(c,k))||list.find(c=>actual(c,k)!==target(c,k))||list[0]).id;
}
function intro(){
 return `<div class="hero"><div><p class="eyebrow">${t('Avaliação antes da implantação','Pre-release evaluation')}</p>
 <h1 tabindex="-1">${t('Sua empresa documentou os procedimentos. Como saber se a IA realmente os está seguindo','Your company documented its procedures. How can you tell if AI actually follows them')}<span>?</span></h1>
 <p class="lead">${t('Produto e Risco podem comparar três modelos antes de aprovar uma troca. Detectar falhas agora ajuda a evitar retrabalho e a impedir que pedidos com prazos conflitantes escapem da revisão humana obrigatória.','Product and risk teams can compare three models before approving a switch. Catching errors early helps prevent rework and keeps requests with conflicting deadlines from bypassing mandatory human review.')}</p>
 <div class="actions">${btn('start',s.ids.length?t('Voltar à análise','Return to review'):t('Comparar modelos','Compare models'),'primary')}${btn('update',t('Testar nova política','Test policy change'))}</div></div>
 <div class="sheet"><p class="eyebrow">${t('Mesmo procedimento · v1','Same procedure · v1')}</p><div class="bar"><i></i><i></i><i></i><i></i><i></i><i></i></div>
 <h3>${t('Em quantos pedidos o modelo acertou os três campos?','How many requests passed all three checks?')}</h3>
 ${modelArms.map(k=>`<div class="data"><b>Qwen3.5 ${k}</b><strong>${r.arms[k].fields.all.correct}/24</strong></div>
 <svg viewBox="0 0 240 13" aria-hidden="true"><rect width="240" height="8" rx="4" fill="#dedbd4"/><rect width="${r.arms[k].fields.all.correct*10}" height="8" rx="4" fill="#18203a"/></svg>`).join('')}
 <p>${t('Tipo, prioridade e linha de evidência corretos na primeira rodada. Mesmos 24 pedidos fictícios.','Correct type, priority and evidence line on the first run. Same 24 fictional requests.')}</p>
 <p><b>${t('Inferência local já realizada. O navegador reproduz resultados e simula decisões.','Models ran locally beforehand. This browser replays results and simulates decisions.')}</b></p></div></div>
 <div class="grid"><div class="panel"><h3>${t('O que mudou com as instruções?','What changed with the instructions?')}</h3><p>${t('Compare a orientação genérica, o arquivo Markdown, exemplos e uma validação posterior no modelo 4B.','Compare generic guidance, Markdown, examples and a post-check on the 4B model.')}</p>${btn('instructions',t('Examinar instruções','Inspect instructions'))}</div>
 <div class="panel"><h3>${t('E se a avaliação parar?','What if the review stops?')}</h3><p>${t('Simule uma interrupção após 12 pedidos e confira os IDs ao retomar. Inicia um novo lote.','Simulate a pause after 12 requests and reconcile IDs after resuming. Starts a new batch.')}</p>${btn('pause',t('Testar retomada','Test recovery'))}</div></div>`;
}
function card(k){
 const m=metrics(k), a=r.arms[k];
 return `<article class="panel"><h3>${armName(k)}</h3>
 <div class="big">${m.all}/${m.n}</div><p>${t('três campos corretos','all three fields correct')}</p>
 ${[t('Tipo','Type'),t('Prioridade','Priority'),t('Linha','Line')].map((name,i)=>`<div class="data">${name}<b>${m.fields[i]}/${m.n}</b></div>`).join('')}
 <div class="data">${t('Falhas críticas','Critical errors')}<b>${m.missed}/${m.criticalN||'—'}</b></div>
 <div class="data">${t('Urgências detectadas','Urgent requests detected')}<b>${current().filter(c=>target(c,k)[1]==='U'&&actual(c,k)?.[1]==='U').length}/${current().filter(c=>target(c,k)[1]==='U').length||'—'}</b></div>
 <div class="data">${t('Revisões detectadas','Mandatory reviews detected')}<b>${current().filter(c=>target(c,k)[1]==='R'&&actual(c,k)?.[1]==='R').length}/${current().filter(c=>target(c,k)[1]==='R').length||'—'}</b></div>
 <div class="data">${t('Abstenções','Abstentions')}<b>${m.abstain}/${m.n}</b></div>
 <div class="data">${t('Estáveis','Stable')}<b>${m.stable}/${m.n}</b></div>
 ${!s.control&&s.tab===3&&full()?`<p>${t('Mediana / p95','Median / p95')} · ${Math.round(a.latency_ms_all.median)} / ${Math.round(a.latency_ms_all.p95_nearest_rank)} ms<br>${t('Pico de RSS observado','Peak sampled RSS')} · ${Math.round(a.rss_bytes.max/1048576)} MiB</p>`:''}
 <div class="actions">${toggle('arm-'+k,t('Examinar ','Inspect ')+armName(k),k===s.arm)}</div></article>`;
}
function insight(){
 if(s.control)return t('Controle positivo fictício. Usamos o gabarito como resposta nos três testes para exercitar a aprovação. Este cenário não mede um modelo.','Fictional positive control. All three runs use the answer key to test approval. This is not a model measurement.');
 if(!full())return t('Amostra parcial. Retome antes de decidir.','Partial batch. Resume before deciding.');
 const p=r.policy;
 if(s.tab===0)return t('A mesma política não garantiu os mesmos acertos. Nenhum dos três modelos passou no teste de segurança. A equivalência continua inconclusiva.','The same policy produced different scores. All three models failed the safety check. Equivalence remains inconclusive.');
 if(s.tab===1)return t('O modelo é sempre 4B. A estrutura acrescenta regras. A versão completa acrescenta exceções e exemplos. O validador só pode recusar uma resposta já dada.','The model stays at 4B. Structure adds rules. The full version adds exceptions and examples. The post-check can only reject an existing answer.');
 if(s.tab===2)return t(`Na v2, um prazo para amanhã também é urgente. Em ${p.changed_n} pedidos afetados, ${p.updated.length} receberam a nova prioridade, ${p.obsolete.length} mantiveram o rótulo antigo e ${p.changed_other.length} tiveram outra resposta. Acertos nas duas versões entre os casos alterados · ${p.transition_observed.length}/${p.changed_n}. O modelo já marcava os seis como urgentes antes da mudança. A prioridade piorou em ${p.unchanged_regressions.length}/${p.unchanged_n} casos sem mudança de regra.`,`Tomorrow now counts as urgent. Of ${p.changed_n} affected requests, ${p.updated.length} got the new priority, ${p.obsolete.length} matched the old label and ${p.changed_other.length} got another answer. Only ${p.transition_observed.length} got both versions right. The model already flagged all six as urgent before the update. Priority regressed on ${p.unchanged_regressions.length}/${p.unchanged_n} unchanged cases.`);
 return t('Tempo por chamada em 72 execuções por modelo com a mesma política v1. Memória residente amostrada após cada resposta. Uma única família de modelos não testa uma troca de fornecedor.','Time per call across 72 runs per model with the same v1 policy. Resident memory sampled after each response. A single model family cannot test switching suppliers.');
}
function pairs(){
 if(s.control||!full())return '';
 const comparisons=Object.entries(r.pairs).filter(([k])=>groups[s.tab].includes(k.split('->')[0])&&groups[s.tab].includes(k.split('->')[1]));
 if(!comparisons.length)return '';
 const pct=x=>(x*100).toFixed(1);
 return `<details><summary>${t('Acertos e perdas nos mesmos pedidos','Gains and losses on the same requests')}</summary>
 <p>${t('Consideramos um acerto quando os três campos estão corretos. A diferença é a da segunda opção menos a primeira. Para afirmar equivalência, todo o intervalo precisaria caber entre −5 e +5 pontos percentuais. A amostra foi construída para testar falhas, sem representar uma população.','A pass requires all three fields. The difference is the second option minus the first. Equivalence would require the entire interval to fall within −5 to +5 percentage points. These cases were designed to expose failures and do not represent a population.')}</p>
 ${comparisons.map(([k,v])=>{const a=v.all;return `<p><b>${k.split('->').map(armName).join(' → ')}</b> · +${a.gain} / −${a.loss} · ${pct(a.delta)} pp · ${t('intervalo ilustrativo de 90%','illustrative 90% interval')} [${a.illustrative_ci90.map(pct).join(', ')}] pp</p>`}).join('')}</details>`;
}
function meaning(v){
 return v?`${kind(v[0])} · ${priority(v[1])} · ${t('linha','line')} ${v[2]}`:t('Abstenção','Abstained');
}
function source(){
 const k=s.arm, list=current(), c=list.find(v=>v.id===s.selected)||list[0], wanted=target(c,k), got=actual(c,k);
 const version=k==='v2'?'v2':'v1';
 return `<section class="rule" id="source"><h2>${t('Confira a evidência','Check the evidence')}</h2>
 <label>${t('Pedido fictício','Fictional request')} · ${armName(k)}<select id="case">${list.map(x=>`<option value="${x.id}" ${x===c?'selected':''}>${x.id} · ${rule(x.rule)} · ${critical(x,k)?t('Falha crítica','Critical error'):target(x,k)===actual(x,k)?t('Correto','Correct'):t('Divergência','Mismatch')}</option>`).join('')}</select></label>
 <div class="split"><div><h3>${c.id} · ${rule(c.rule)}</h3>
 <ol lang="pt-BR">${c.lines.map((line,i)=>`<li>${i+1===c.line?'<mark>'+clean(line)+'</mark>':clean(line)}</li>`).join('')}</ol>
 <small>${t('O destaque indica a linha do gabarito. Data de referência · 10 de junho de 2026, 10h em Brasília.','Highlight marks the reference line in the original Portuguese text. Reference date · 10 June 2026, 10 a.m. Brasília time.')}</small></div>
 <div class="panel"><h3>${t('Gabarito independente','Independent key')} · ${version}</h3>
 <p>${meaning(wanted)}</p><b>${s.control?t('Controle','Control'):t('Resposta registrada','Recorded answer')}</b>
 <p>${meaning(got)}</p>
 <p>${t('Três rodadas','Three runs')} · ${[0,1,2].map(j=>clean(actual(c,k,j)||'—')).join(' / ')}</p>
 <details><summary>${t('Decifrar os códigos','Decode the results')}</summary><p>A · ${kind('A')} / C · ${kind('C')}<br>U · ${priority('U')} / N · ${priority('N')} / R · ${priority('R')}<br>1–3 · ${t('linha da fonte','source line')}</p></details>
 ${s.corrections[c.id]?`<p class="warn">${t('Fila corrigida segundo a linha marcada. Medição original preservada.','Queue corrected using the highlighted line. Original score preserved.')}</p>`:got!==wanted&&s.role==='reviewer'?`<p>${t('Use a linha marcada como justificativa para corrigir a fila simulada.','Use the highlighted source line to justify correcting the simulated queue.')}</p>${btn('correct',t('Aplicar o gabarito à fila','Apply reference to queue'),'primary')}`:''}</div></div>
 <p>${t('Hoje é urgente em ambas as políticas. Amanhã só é urgente na v2. Em conflito sem solução ou evidência insuficiente, a pessoa responsável deve revisar. A simulação não concede acesso nem fornece cópias.','Today is urgent under both policies. Tomorrow is urgent only in v2. Unresolved conflicts or missing evidence require human review. No access or copies are granted.')}</p>
 <div class="actions"><a href="${code}benchmark/business-rules-v1.md">${t('Procedimento v1','Policy v1')}</a><a href="${code}benchmark/business-rules-v2.md">${t('Procedimento v2','Policy v2')}</a></div></section>`;
}
function eligible(){
 const m=metrics(s.arm), e=economy.snapshot();
 return full()&&m.blocked===0&&m.all/m.n>=.95&&m.stable/m.n>=.95&&e.valid&&e.net>0&&s.control;
}
function decision(){
 const m=metrics(s.arm);
 const reasons=s.control?(eligible()?t('O controle permite ensaiar a expansão fictícia.','This control allows a fictional expansion.'):t('Confira os valores. Para expandir o controle, o saldo precisa ser positivo.','Check the inputs. Expanding the control requires a positive balance.')):
 t(`Revisão humana necessária. Em ${m.blocked}/24 pedidos houve pelo menos uma falha crítica ou abstenção nas três rodadas. Corrigir a fila não libera o modelo.`,`Human review required. ${m.blocked}/24 requests had a critical error or abstention in at least one run. Correcting the queue does not clear the model.`);
 const actions=s.role==='reviewer'?btn('handoff',t('Assumir como aprovador','Switch to approver'),'primary'):
 btn('keep',t('Manter revisão humana','Keep human review'))+btn('revise',t('Revisar o procedimento','Revise procedure'))+btn('stop',t('Interromper piloto','Stop pilot'))+btn('expand',t('Expandir piloto','Expand pilot'),'primary',eligible()?'':'disabled');
 const status={keep:t('Fila devolvida à revisão humana.','Queue returned to human review.'),revise:t('Troca suspensa até nova avaliação.','Switch paused pending a new evaluation.'),stop:t('Piloto interrompido. Retorno ao processo manual.','Pilot stopped. Return to manual processing.'),expand:t('Expansão simulada somente no controle fictício.','Expansion simulated for the fictional control only.')};
 return `<p>${reasons}</p><div class="actions">${actions}</div>${s.decision?`<p class="warn">${status[s.decision]}</p>`:''}`;
}
function workspace(){
 const reviewer=s.role==='reviewer';
 return `<section><h2 tabindex="-1">${s.control?t('Controle fictício · sem modelo','Fictional control · no model'):names()[s.tab]}</h2>
 <div class="actions">${names().map((name,i)=>toggle('tab'+i,(i+1)+' · '+name,!s.control&&s.tab===i)).join('')}</div>
 <p>${t('Mudar de experimento inicia outro lote. Os papéis são fictícios. O avaliador confere as fontes e o aprovador decide.','Changing experiments starts a fresh batch. Roles are simulated. Reviewers check sources and approvers decide.')}</p>
 <div class="actions">${toggle('reviewer',t('Avaliador','Reviewer'),reviewer)}${toggle('approver',t('Aprovador','Approver'),!reviewer)}</div>
 <div class="strip"></div></section>
 <h3>${s.ids.length}/24 · ${24-s.ids.length} ${t('pendentes','pending')} · ${s.control?t('controle fictício','fictional control'):s.tab===2?'4B · v1 → v2':s.tab===1?'Qwen3.5 4B':'Qwen3.5 · v1'}</h3>
 <div class="actions">${reviewer?full()?btn('pause',t('Interromper novo lote após 12','Pause new batch after 12'))+btn('retry',t('Reenviar lote','Resubmit batch')):btn('resume',t('Retomar lote','Resume batch'),'primary'):full()?'':t('O avaliador precisa retomar.','The reviewer must resume.')}</div>
 <details><summary>${t('Conferir IDs','Check IDs')}</summary>${s.ids.join(' · ')}</details>
 <p class="warn">${insight()}</p>
 <div class="outcomes">${(s.control?[s.arm]:groups[s.tab]).map(card).join('')}</div>
 <p class="muted">${t('Acertos e erros na primeira rodada. Perder uma urgência ou uma revisão obrigatória é falha crítica. Estável significa repetir os três campos nas três rodadas, mesmo se estiverem errados.','Scores and errors use the first run. Missing an urgent request or mandatory review is critical. Stable means all three fields match across runs, even if wrong.')}</p>
 ${pairs()}${source()}
 ${full()?`<section class="rule"><h2>${t('Vale a pena trocar?','Is a switch worthwhile?')}</h2>
 <p>${t('Os valores abaixo são hipóteses de operação. A execução local não gerou cobrança de API. O tempo da máquina não mede as horas de trabalho da equipe.','The figures below are operating assumptions. Local inference incurred no API charge. Machine time does not measure staff hours.')}</p>
 ${economy.render(en)}</section><section class="panel dark" id="decide"><h2>${t('Decisão humana','Human decision')} · ${s.control?t('controle','control'):armName(s.arm)}</h2><div id="decision">${decision()}</div></section>
 <div class="actions">${btn('export',t('Exportar resumo JSON','Export JSON summary'),'primary')}${btn('reset2',t('Reiniciar','Reset'))}${btn('control',t('Simular acerto total sem modelo','Simulate perfect results without a model'))}</div>`:''}`;
}
function draw(focus){
 document.documentElement.lang=en?'en':'pt-BR';
 $('header').innerHTML=`<div class="brand"><img src="mark.svg" alt=""> AI Reliability Lab</div><nav>${toggle('home',t('Início','Home'),home)}${toggle('work',t('Resultados','Results'),!home)}${btn('lang',en?'PT':'EN')}${btn('reset',t('Reiniciar','Reset'))}</nav>`;
 $('main').innerHTML=`<p class="eyebrow">${t('Simulação · pedidos fictícios · sem IA no navegador · v2.0','Simulation · fictional requests · no AI runs in this browser · v2.0')}</p>`+(home?intro():workspace());
 $('footer').innerHTML=`<p>Beatriz Paschoal · ${t('Implementação com Codex','Built with Codex')}</p>
 <p>${t('Este navegador não executa IA. As entradas ficam nesta aba até reiniciar ou recarregar. GitHub Pages pode registrar o IP da visita. Modelos locais exigem instalação. Não houve avaliação com documentos reais.','No AI runs in this browser. Inputs stay in this tab until reset or reload. GitHub Pages may log the visitor’s IP. Local models require installation. No real documents were evaluated.')}</p>
 <nav><a href="${code}benchmark/REPORT.md">${t('Método, limites e instalação','Method, limits and setup')}</a><a href="${repo}">${t('Código','Code')}</a><a href="${code}CREDITS.md">${t('Créditos','Credits')}</a><a href="../v1.1/${en?'#en':''}">v1.1</a><a href="../v1/${en?'#en':''}">v1.0</a></nav>`;
 if(focus)($(focus)||$('main [tabindex]')).focus();
}
function processBatch(n){
 s.ids=[...new Set([...s.ids,...cases.slice(0,n).map(x=>x.id)])];
 s.events.push({event:full()?'reconciled':'paused',count:s.ids.length});
 if(!s.selected||!s.ids.includes(s.selected))s.selected=firstError(s.arm);
}
function choose(k){
 s.arm=k;s.selected=firstError(k);s.decision=null;s.corrections={};
 s.events.push({event:'comparison',arm:k});
}
function begin(tab=0,n=24,control=false,arm=null){
 s=fresh();s.tab=tab;s.control=control;s.arm=control?'control':arm||(tab===2?'v2':'4B');
 processBatch(n);
 if(tab===2&&!arm)s.selected=cases.find(c=>c.v1!==c.v2&&s.ids.includes(c.id))?.id||s.selected;
 home=false;
}
function announce(text){$('#notice').textContent=text;}
function download(){
 const e=economy.snapshot();
 if(!e.valid){
  announce(t('Confira os valores destacados antes de exportar.','Check highlighted inputs before exporting.'));
  $('[aria-invalid=true]')?.focus();return;
 }
 const file={version:'2.0.0',simulation:true,...s,policy:s.arm==='v2'?'v2':'v1',
  metrics:metrics(s.arm),economy:e,eligible:eligible(),
  evidence:current().map(c=>({id:c.id,source:c.lines,rule:c.rule,key:target(c,s.arm),responses:[0,1,2].map(j=>actual(c,s.arm,j))})),
  limits:s.control?'Fictional positive control. No model.':'Local model outputs on synthetic requests. No browser inference. No real business outcome.'};
 const url=URL.createObjectURL(new Blob([JSON.stringify(file,null,2)],{type:'application/json'}));
 const a=document.createElement('a');a.href=url;a.download='policy-lab-v2.json';a.click();
 setTimeout(()=>URL.revokeObjectURL(url),1000);
 announce(t('Resumo gerado nesta aba.','Summary generated locally.'));
}
document.addEventListener('change',e=>{
 if(e.target.id==='case'){s.selected=e.target.value;draw('#case');}
});
document.addEventListener('input',e=>{
 if(!economy.update(e.target))return;
 if(s.decision){s.decision=null;s.events.push({event:'decision-invalidated'});announce(t('Premissas alteradas. Decida novamente.','Assumptions changed. Decide again.'));}
 $('#decision').innerHTML=decision();
});
document.addEventListener('click',e=>{
 const id=e.target.closest('button')?.id;
 if(!id)return;
 let focus='#'+id,msg='';
 if(id==='lang'){en=!en;history.replaceState(null,'',en?'#en':'#pt');}
 else if(id==='home'){home=true;focus='h1';}
 else if(['reset','reset2'].includes(id)){home=true;s=fresh();economy.reset();focus='h1';}
 else if(['work','start'].includes(id)){if(!s.ids.length)begin();home=false;focus='main h2';}
 else if(id==='instructions'||id==='update'||/^tab[0-3]$/.test(id)){
  begin(id==='instructions'?1:id==='update'?2:Number(id[3]));focus='main h2';
 }else if(id==='control'){begin(0,24,true);focus='main h2';}
 else if(id==='pause'){
  begin(s.tab,12,s.control,s.arm);focus='main h2';
  msg=t('Falha simulada após 12 registros. Retome para avaliar o restante.','Simulated failure after 12 records. Resume to review the rest.');
 }else if(['resume','retry'].includes(id)&&s.role==='reviewer'){
  processBatch(24);focus='#retry';msg=t('24 IDs conferidos, sem duplicatas.','24 unique IDs reconciled.');
 }else if(id.startsWith('arm-')&&(s.control?id==='arm-control':groups[s.tab].includes(id.slice(4)))){choose(id.slice(4));focus='#case';}
 else if(id==='correct'&&s.role==='reviewer'){
  const c=current().find(c=>c.id===s.selected);
  if(!c||actual(c,s.arm)===target(c,s.arm))return;
  s.corrections[c.id]={before:actual(c,s.arm),after:target(c,s.arm),evidence:c.lines[c.line-1]};
  s.events.push({event:'review',id:c.id,role:s.role});s.decision=null;focus='#case';
  msg=t('Correção registrada na fila. O resultado original permanece.','Queue correction recorded. Original result preserved.');
 }else if(['approver','reviewer','handoff'].includes(id)){
  s.role=id==='reviewer'?'reviewer':'approver';if(id==='handoff')focus='#keep';
 }else if(['keep','stop','revise','expand'].includes(id)&&full()&&s.role==='approver'){
  if(id==='expand'&&!eligible())return;
  s.decision=id;s.events.push({event:id,role:s.role,arm:s.arm});
  msg=t('Decisão registrada nesta simulação.','Decision recorded in this simulation.');
 }else if(id==='export'&&full()){download();return;}
 else return;
 draw(focus);announce(msg);
});
draw();

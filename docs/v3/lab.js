'use strict';
const data={...archive,...latest}, base='https://github.com/mbpaschoal/ai-reliability-lab';
let en=location.hash.startsWith('#en');
const t=(pt,english)=>en?english:pt, $=s=>document.querySelector(s);
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const button=(id,text,cls='',props='')=>`<button id="${id}" class="${cls}" ${props}>${esc(text)}</button>`;
const toggle=(id,text,on)=>button(id,text,'',`aria-pressed="${on}"`);
const modelName=m=>({qwen:'Qwen3.5 4B',granite:'Granite 3.3 2B',phi:'Phi-4 Mini'})[m];
const pick=(id,label,entries,selected)=>`<label>${label}<select id="${id}">${entries.map(([value,title])=>`<option value="${esc(value)}" ${selected===value?'selected':''}>${esc(title)}</option>`).join('')}</select></label>`;
const experiments=()=>[
 ['N',t('v3 · Identificadores','v3 · Source IDs'),'id-study','3.0.0'],
 ['R',t('v3 · Regressão em M','v3 · M regression'),'id-study','3.0.0'],
 ['M',t('v2.4 · Datas e citações','v2.4 · Dates and quotes'),'source-study','2.4.0'],
 ['L',t('v2.3 · Regras em Python','v2.3 · Python rules'),'fact-study','2.3.0'],
 ['K',t('v2.2 · Hermes local','v2.2 · Local Hermes'),'agent-study','2.2.0'],
 ['J',t('v2.1 · Formato de saída','v2.1 · Response format'),'diagnostic','2.1.0'],
 ...[t('Portabilidade','Portability'),t('Instruções','Instructions'),t('Mudança de política','Policy update'),t('Troca de modelo','Model change')].map((x,i)=>['H'+i,'v2 · '+x,'benchmark','2.0.0'])
];
const variants=()=>({
 N:{B:t('Anterior · v2.4','Previous · v2.4'),I:t('Por ID · v3','By ID · v3')},
 M:{'00':t('Original','Original'),'10':t('Sem data no exemplo','No example date'),'01':t('Citação','Quote'),'11':t('Ambas','Both')},
 L:{B:t('Modelo decide','Model decides'),raw:t('Python sem filtro','Unfiltered Python'),E:t('Python com filtro','Filtered Python')},
 K:{A:t('Direto','Direct'),B:'Hermes · skill',C:t('Em etapas','Stepwise'),D:t('Com verificações','With checks')},
 J:{generic:t('Genérica','Generic'),structured:'P1–P3','4B':'AU2',plain:t('Sem #','No #'),spaced:'A U 2',words:t('Palavras','Words'),free:t('Livre','Free'),steps:t('Etapas','Steps'),validated:t('Validador','Post-check'),v2:'AU2 · v2',words2:t('Palavras · v2','Words · v2')},
 H0:{'2B':'Qwen 2B','4B':'Qwen 4B','9B':'Qwen 9B'},
 H1:{generic:t('Genérica','Generic'),structured:'P1–P3','4B':t('Completa','Full'),validated:t('Com validação','Validated')},
 H2:{'4B':t('Prazo até hoje','Due by today'),v2:t('Prazo até amanhã','Due by tomorrow')},
 H3:{'2B':'Qwen 2B','4B':'Qwen 4B','9B':'Qwen 9B'}
});
const choice=()=>variants()[s.study==='R'?'N':s.study];
const docset=()=>data[s.study[0]];
const idStudy=()=>['N','R'].includes(s.study);
const policy2=arm=>arm==='v2'||arm==='words2';
const target=(d,arm)=>policy2(arm)?d.v2:d.v1;
const current=(arm=s.arm,model=s.model)=>docset().models[model][arm];
const total=()=>docset().docs.length;
const fresh=()=>({study:'N',model:'qwen',arm:'I',active:0,count:24,role:'analyst',decisions:{},decision:'',log:[]});
let s=fresh(),page='home';
function setStudy(key){
 const model=s.model;
 s=fresh();s.study=key;s.model=key[0]==='H'?'qwen':model;
 s.arm=({N:'I',R:'I',M:'10',L:'E',K:'D',J:'steps',H0:'4B',H1:'validated',H2:'v2',H3:'9B'})[key];
 s.count=total();s.active=firstMiss();
}
function measure(arm=s.arm,model=s.model){
 const run=current(arm,model),docs=docset().docs.slice(0,s.count);
 const count=fn=>docs.filter((d,i)=>fn(target(d,arm),run.codes[i][0],run.codes[i])).length;
 const hit=(p)=>count((g,x)=>g[1]===p&&x?.[1]===p);
 return {n:docs.length,all:count((g,x)=>g===x),u:hit('U'),uN:count(g=>g[1]==='U'),r:hit('R'),rN:count(g=>g[1]==='R'),
 abstain:count((g,x)=>!x),stable:run.codes[0].length<2?null:count((g,x,arr)=>x&&arr.every(y=>y===x)),
 critical:count((g,x,arr)=>g[1]!=='N'&&arr.some(y=>y?.[1]!==g[1])),
 fields:[0,1,2].map(j=>count((g,x)=>x?.[j]===g[j]))};
}
function firstMiss(){
 const docs=docset().docs.slice(0,s.count),codes=current().codes;
 const urgent=docs.findIndex((d,i)=>target(d,s.arm)[1]==='U'&&codes[i][0]?.[1]!=='U');
 return urgent>=0?urgent:Math.max(0,docs.findIndex((d,i)=>target(d,s.arm)!==codes[i][0]));
}
const priority=p=>({N:t('Normal','Normal'),U:t('Urgente','Urgent'),R:t('Revisão obrigatória','Mandatory review')})[p];
const kind=k=>k==='A'?t('Acesso','Access'):t('Cópia','Copy');
const describe=x=>x?`${kind(x[0])} · ${priority(x[1])} · ${t('linha','line')} ${x[2]}`:t('Sem proposta','No proposal');
const eventName=k=>({outro:t('Outro assunto','Other'),prazo:t('Prazo vigente','Active deadline'),correção:t('Alteração','Amendment'),descartado:t('Descartado','Discarded'),rotina:t('Rotina','Routine'),incerto:t('Incerto','Uncertain')})[k];
function symbol(g,x){return !x?'–':g===x?'✓':'×'}
function tracks(){
 const colors=['#eb215c','#fc7115','#ffbb05','#03a366','#1665dc','#8037cd'];
 return `<div class="illustration" aria-hidden="true"><svg viewBox="0 0 615 440">
 ${colors.map((col,i)=>`<path d="M 620 ${70+i*14} H 442 A ${112-i*14} ${112-i*14} 0 1 0 ${554-i*14} 182 V 235 A ${112-i*14} ${112-i*14} 0 0 1 442 ${347-i*14} H 173 A ${112-i*14} ${112-i*14} 0 1 1 ${285-i*14} 235 V 450" fill="none" stroke="${col}" stroke-width="12"/>`).join('')}
 <g text-anchor="middle"><circle cx="173" cy="235" r="31" fill="#18203a"/><path d="M157 234l11 11 21-23" fill="none" stroke="#faf6e9" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
 <circle cx="442" cy="182" r="31" fill="#18203a"/><path d="M432 172l20 20m-20 0l20-20" stroke="#faf6e9" stroke-width="7" stroke-linecap="round"/></g>
 </svg></div>`;
}
function home(){
 return `<section class="intro"><div><h1 tabindex="-1">${t('A nova IA segue as regras da empresa','Does the new AI follow company rules')}<em>?</em></h1>
 <p>${t('Antes de trocar de modelo, Produto e Risco podem conferir se uma melhora na média esconde um prazo perdido.','Before switching models, product and risk teams can check whether a better average hides a missed deadline.')}</p>
 <div class="actions">${button('start',t('Comparar versões','Compare versions'),'primary')}${button('m07',t('Ver prazo perdido','See missed deadline'))}</div>
 <small>${t('24 pedidos fictícios inéditos · três modelos locais · decisão humana','24 fresh synthetic requests · three local models · human decision')}</small></div>${tracks()}</section>
 <div class="paths"><article><h3>${t('A origem do erro','Trace the error')}</h3><p>${t('Veja como a data de diagramação de um manual pode impedir que uma urgência chegue à fila.','See how a manual’s layout date can keep an urgent request out of the queue.')}</p>${button('m04',t('Inspecionar M04','Inspect M04'),'link')}</article>
 <article><h3>${t('O que mudou no teste?','What changed?')}</h3><p>${t('Explore os quatro experimentos iniciais e siga o percurso das instruções em Markdown até os trechos identificados pelo Python.','Explore the four original experiments and trace the path from Markdown instructions to source IDs in Python.')}</p>${button('history',t('Explorar estudos','Explore studies'),'link')}</article>
 <article><h3>${t('Seu parecer','Your verdict')}</h3><p>${t('Simule uma falha. Retome a revisão e decida se o risco de perder urgências justifica interromper a troca.','Simulate a failure. Resume the review and decide whether the risk of missing urgent cases warrants stopping the switch.')}</p>${button('incident',t('Simular interrupção','Simulate interruption'),'link')}</article></div>
 <p class="note">${t('O navegador reproduz medições feitas localmente. Não executa IA. Identificar erros antes da implantação ajuda a evitar atrasos e retrabalho.','The browser replays local measurements. It runs no AI. Finding mistakes before deployment can help avoid delays and rework.')}</p>`;
}
function warning(key){
 const code=key.replace(/[123]$/,''),n=key.match(/[123]$/)?.[0];
 const labels={request:t('Tipo sem apoio na linha do pedido','Request type unsupported by its line'),
 date:t('A data extraída difere da fonte','Date differs from source'),missing:t('Prazo sem data','Deadline without a date'),unused:t('Data sem função de prazo','Date outside a deadline'),
 multiple:t('Mais de uma data','Multiple dates'),calendar:t('Data inválida','Invalid calendar date'),cancelled:t('Cancelamento ignorado','Cancellation overlooked'),active:t('Prazo vigente ignorado','Active deadline overlooked'),amended:t('Alteração ignorada','Amendment overlooked'),incidental:t('Data incidental tratada como prazo','Incidental date used as deadline'),ignored:t('Prazo não considerado','Deadline ignored'),routine:t('Rotina sem confirmação','Unsupported routine label')};
 return (labels[code]||t('Sem evidência suficiente','Insufficient evidence'))+(n?' · '+t('linha ','line ')+n:'');
}
function causes(x,row,arm){
 if(x)return x[1]==='R'?t('O procedimento exige que uma pessoa resolva a exceção.','The policy requires a person to resolve the exception.'):t('Proposta sujeita à conferência do analista.','The proposal requires analyst review.');
 const issues=(row?.issues||[]).map(warning);
 if(row?.bad?.length)issues.push(t('Citação divergente','Quote mismatch')+' · '+row.bad.map(k=>k==='request'?t('pedido','request'):t('linha ','line ')+k.slice(-1)).join(', '));
 return issues.length?issues.join(' / '):row?t('Sem fonte decisiva.','No decisive source.'):t('O registro histórico não traz uma resposta utilizável. Veja o método para os limites desse teste.','The archive has no usable answer. See the method for this study’s limits.');
}
function comparison(){
 const hs=s.study[0]==='H', arms=Object.entries(choice());
 const tableRows=hs?arms.map(([a,label])=>[s.model,a,label]):Object.keys(docset().models).map(m=>[m,s.arm,modelName(m)]);
 const v=measure();
 const a=s.arm;
 const sample=s.study==='N'?t('N · teste inédito','N · fresh test'):s.study==='R'?t('M · regressão conhecida','M · known regression'):t('Amostra histórica ','Historical sample ')+s.study[0];
 const [key,name,path,tag]=experiments().find(x=>x[0]===s.study);
 const tips={
 H0:t('O mesmo procedimento funciona em três tamanhos de Qwen?','Does one procedure work across three Qwen sizes?'),
 H1:t('Compare a instrução genérica, a estruturada, a política completa e a validação.','Compare generic instructions, structured instructions, full policy and validation.'),
 H2:t('Na v2 da regra, um vencimento amanhã também é urgente. Compare a decisão com o gabarito de cada política.','Under policy v2, a deadline tomorrow is urgent too. Compare each decision against its own reference.'),
 H3:t('Verifique as urgências e a estabilidade antes de recomendar um modelo menor.','Check urgent cases and stability before recommending a smaller model.'),
 J:t('Quanto o formato da resposta influencia o resultado?','How much does the response format affect results?'),
 K:t('Compare a chamada direta, as instruções do Hermes, as etapas e as verificações.','Compare direct calls, Hermes instructions, staged calls and checks.'),
 L:t('Separe a decisão da IA do cálculo em Python antes e depois dos controles.','Compare model decisions with Python decisions before and after the checks.'),
 M:t('Teste o efeito da data no exemplo e da exigência de quatro citações exatas.','Test the example date and the four exact quotes requirement.'),
 R:t('O teste repetiu os mesmos 24 documentos da v2.4, uma vez por fluxo. Não some estes resultados aos de N.','One run per workflow on the 24 documents used in v2.4. Keep these results separate from N.'),
 N:t('Na v2.4 a IA transcrevia as datas. Agora identifica o pedido e interpreta os trechos. O Python recupera os originais e aplica as regras.','In v2.4 the model copied dates. Now it selects the request and interprets source lines. Python retrieves the originals and applies the rules.')
 };
 return `<div class="lead"><div class="strip"><span class="label">${sample} · ${v.n}/${total()} ${t('pedidos','requests')}</span><a href="${base}/blob/v${tag}/${path}/REPORT.md">${t('Estudo e limites','Study and limits')}</a></div>
 <h1 tabindex="-1">${name.split(' · ')[1]}<em>.</em></h1><p>${tips[key]}</p><p class="note">${t('Medições de modelos locais em documentos fictícios. Primeira rodada. Retenções contam como erro.','Local model measurements on synthetic documents. First run. Withheld answers count as misses.')}</p></div>
 <div class="bar">${pick('study',t('Estudo','Study'),experiments(),s.study)}
 ${hs?'':pick('model',t('Modelo','Model'),Object.keys(docset().models).map(m=>[m,modelName(m)]),s.model)}
 ${pick('arm',t('Condição','Condition'),arms,a)}</div>
 <div class="split"><div><h2>${t('Qual versão acertou?','Which version got it right?')}</h2>
 ${idStudy()?arms.map(([k,label])=>{const m=measure(k);return `<div class="stats"><div class="strip"><b>${label}</b><b>${m.all}/${m.n}</b></div><svg class="track" viewBox="0 0 240 12" preserveAspectRatio="none" aria-hidden="true"><rect class="${k==='I'?'candidate':''}" width="${240*m.all/m.n}" height="12" rx="5"/></svg></div>`}).join(''):''}
 <table><caption>${t('Acertos por pedido e por prioridade','Correct requests and priority labels')}</caption><thead><tr><th scope="col">${hs?t('Condição','Condition'):t('Modelo','Model')}</th><th scope="col">${t('Tudo','Exact')}</th><th scope="col">${t('Urgência','Urgent')}</th><th scope="col">${t('Revisão','Review')}</th></tr></thead><tbody>${tableRows.map(([m,k,title])=>{const x=measure(k,m);return `<tr class="${m===s.model&&k===s.arm?'current':''}"><th scope="row">${title}</th><td>${x.all}/${x.n}</td><td>${x.u}/${x.uN}</td><td>${x.r}/${x.rN}</td></tr>`}).join('')}</tbody></table>
 <p class="note">${t('Tudo exige tipo, prioridade e linha de evidência corretos juntos. Revisão é uma decisão explícita. Retenção significa que o fluxo não emitiu proposta.','Exact requires the right type, priority and evidence line together. Review is an explicit decision. A hold means the workflow issued no proposal.')}</p>${regressions()}</div>
 <aside class="side"><div class="label">${hs?choice()[a]:modelName(s.model)+' · '+choice()[a]}</div>
 <div class="tally">${v.uN-v.u}/${v.uN}</div><h3>${t('urgências não identificadas','urgent cases missed')}</h3>
 <dl>${[[t('Respostas retidas','Answers withheld'),v.abstain+'/'+v.n],[t('Tipo correto','Correct type'),v.fields[0]+'/'+v.n],[t('Prioridade correta','Correct priority'),v.fields[1]+'/'+v.n],[t('Linha correta','Correct line'),v.fields[2]+'/'+v.n],[t('Resposta válida estável','Stable valid answer'),v.stable==null?t('1 rodada','1 run'):v.stable+'/'+v.n],[t('P95 por pedido','Request latency p95'),current().p95+' ms']].map(([k,x])=>`<dt>${k}</dt><dd>${x}</dd>`).join('')}</dl>
 <p><strong>${t('Revisão humana em todos os casos.','Human review for every request.')}</strong></p>
 <small>${t('P95 considera a amostra completa ('+current().n+' execuções). Estável significa repetir uma proposta válida, mesmo errada. P95 é o tempo em que 95% das execuções terminaram. R$ 0 em serviços. Energia e tempo humano sem preço estimado.','P95 covers the full sample ('+current().n+' runs). Stable means repeating a valid proposal, even if wrong. P95 is the time by which 95% of runs finished. R$ 0 in service charges. Energy and staff time were not priced.')}</small></aside></div>`;
}
function evidence(){
 const i=s.active, d=docset().docs[i], run=current(), x=run.codes[i][0], g=target(d,s.arm), detail=run.detail?.[i];
 const alt=s.arm==='I'?'B':'I', f=detail?.facts;
 const p=policy2(s.arm)?'v2':'v1';
 const url=idStudy()&&s.arm==='I'?'id-study/business-rules-v1.1.md':'benchmark/business-rules-'+p+'.md';
 const rule=g[1]==='R'?t('P4 · Conflito ou prazo incerto exige revisão.','P4 · A conflict or uncertain deadline requires review.'):p==='v2'?t('P2 · Urgente até amanhã, inclusive.','P2 · Urgent through tomorrow.'):t('P2 · Prazo até hoje é urgente. Depois de hoje ou rotina expressa é normal.','P2 · Due by today is urgent. Later deadlines or explicit routine are normal.');
 return `<section id="inspection" class="divider"><div class="strip"><h2 tabindex="-1" id="case-title">${t('Inspecionar pedido','Inspect request')} ${d.id}</h2>
 ${button('miss',t('Ver divergência','Find mismatch'))}</div>
 <div class="matrix">${docset().docs.slice(0,s.count).map((c,j)=>{const y=run.codes[j][0],z=target(c,s.arm);return `<button id="case-${j}" aria-pressed="${i===j}" aria-label="${c.id} · ${!y?t('Retido','Withheld'):y===z?t('Acerto','Match'):t('Erro','Error')}" class="${!y?'hold':y!==z?'wrong':''}">${c.id}<b>${symbol(z,y)}</b></button>`}).join('')}</div>
 <p class="note">${t('✓ Acerto · × Erro · – Retido. O destaque identifica a seleção.','✓ Match · × Error · – Withheld. The dark background marks your selection.')}</p>
 <div class="split"><div><h3>${t('Documento original','Source document')}</h3>
 <p class="note">${t('Português · 10 de junho de 2026 · trecho destacado pelo gabarito','Portuguese · 10 June 2026 · reference line highlighted')}</p>
 <ol class="steps">${d.lines.map((line,j)=>`<li><span class="num">${j+1}</span><div><blockquote lang="pt-BR">${+g[2]===j+1?'<mark>'+esc(line)+'</mark>':esc(line)}</blockquote>
 ${f?`<small>${t('Interpretação','Interpretation')} · ${eventName(f.events[j])} ${f.dates[j]?' · '+esc(f.dates[j]):''} ${f.request===j+1?t(' · Pedido selecionado',' · Selected request'):''}</small>`:''}</div></li>`).join('')}</ol>
 <p><b>${rule}</b></p><p>${t('P4 · Ignore datas canceladas. Uma correção explícita substitui prazos anteriores.','P4 · Ignore canceled dates. An explicit amendment supersedes earlier deadlines.')}</p>
 <a href="${base}/blob/v3.0.0/${url}">${t('Ler política em Markdown','Read Markdown policy')}</a>${oracle(d)}</div>
 <aside class="side"><h3>${t('Decisão de referência','Reference decision')}</h3><p><strong>${describe(g)}</strong></p><hr>
 ${detail&&'raw' in detail?`<div class="note">${t('Python antes das verificações','Python before checks')}</div><p>${describe(detail.raw)}</p>`:''}
 <div class="note">${choice()[s.arm]} · ${t('resultado','result')}</div><h3>${describe(x)}</h3>
 <p>${causes(x,detail,s.arm)}</p>
 ${idStudy()?`<hr><div class="note">${choice()[alt]}</div><p>${describe(current(alt).codes[i][0])}</p><p class="note">${causes(current(alt).codes[i][0],current(alt).detail[i],alt)}</p>`:''}
 <p class="note">${t('Rodadas','Runs')} · ${run.codes[i].map(z=>z||'–').join(' / ')}</p>
 <p>${button('review',t('Abrir revisão simulada','Open simulated review'))}</p>
 </aside></div></section>`;
}
function session(){
 const docs=docset().docs.slice(0,s.count),d=docs[s.active],g=target(d,s.arm),x=current().codes[s.active][0],v=measure();
 const full=s.count===total(), analyst=s.role==='analyst', eco=economy.snapshot();
 const final={fix:t('Corrigir e retestar','Correct and retest'),stop:t('Interromper a troca','Stop the switch')};
 return `<section id="review-area" class="divider"><h2 tabindex="-1" id="review-title">${t('Revisão simulada','Simulated review')}</h2>
 <p>${t('Os papéis são fictícios. Uma correção fica separada da medição. Nada é enviado a uma pessoa real.','Roles are fictional. Corrections stay separate from measurements. No real person receives these requests.')}</p>
 <div class="actions">${toggle('analyst',t('Analista','Analyst'),analyst)}${toggle('approver',t('Aprovador','Approver'),!analyst)}</div>
 <div class="split"><div><h3>${t('Fila do analista','Analyst queue')} · ${s.count}/${total()}</h3>
 <p>${full?t('Lote completo, sem IDs duplicados.','Complete batch, no duplicate IDs.'):t('Interrupção simulada. Só os pedidos já processados entram nas métricas. Retome para concluir.','Simulated interruption. Metrics cover processed requests only. Resume to finish.')}</p>
 <p>${Object.keys(s.decisions).length} ${t('conferidos','checked')} · ${s.count-Object.keys(s.decisions).length} ${t('pendentes','pending')}</p>
 ${analyst?`<div class="actions">${button(full?'pause':'resume',full?t('Novo lote com falha','New interrupted batch'):t('Retomar lote','Resume batch'),'primary')}${full?button('retry',t('Reprocessar','Retry')):''}</div>`:''}
 <h3>${d.id} · ${s.decisions[d.id]?t('Conferido','Checked'):t('Aguardando análise','Awaiting review')}</h3>
 <p>${t('Proposta','Proposal')} · ${describe(x)}</p><p>${t('Referência','Reference')} · ${describe(g)}</p>
 <div class="actions">${button('inspect',t('Conferir fonte','Check source'))}
 ${analyst?button('correct',s.decisions[d.id]?t('Desfazer revisão','Undo review'):x===g?t('Confirmar proposta','Confirm proposal'):t('Usar referência','Use reference')):''}</div>
 <p class="note">${t('Mudar de estudo, modelo ou condição inicia outra fila. O reinício e a recarga apagam o estado local.','Changing study, model or condition opens a new queue. Resetting or reloading clears local state.')}</p></div>
 <aside class="side"><h3>${t('Troca bloqueada','Switch blocked')}</h3>
 <p>${v.critical} ${t('pedidos com perda de urgência ou revisão em pelo menos uma rodada.','requests missed urgency or mandatory review in at least one run.')}</p>
 <p>${t('O estudo usa exemplos fictícios. Mesmo um retorno positivo não autoriza operação real.','This study uses synthetic examples. Even a positive return cannot authorize live use.')}</p>
 ${!analyst?`<div class="actions">${button('expand',t('Expandir','Expand'),'','disabled')}${Object.entries(final).map(([k,y])=>button(k,y,'',full&&eco.valid?'':'disabled')).join('')}</div>${!full||!eco.valid?t('Complete o lote e confira as premissas.','Complete the batch and check the assumptions.'):''}`:t('Alterne para aprovador para registrar o parecer.','Switch to approver to record a verdict.')}
 <p><strong>${final[s.decision]||t('Parecer pendente','Verdict pending')}</strong></p>
 <div class="actions">${button('export',t('Exportar JSON','Export JSON'))}${button('reset',t('Reiniciar','Reset'))}</div></aside></div>
 <details id="economics"><summary>${t('Simular custos e retorno em reais','Simulate costs and return in BRL')}</summary>${economy.render(en)}</details></section>`;
}
function draw(focus,msg=''){
 const paired=$('#replacement')?.open;
 const opened=$('#economics')?.open;
 document.documentElement.lang=en?'en':'pt-BR';
 $('header').innerHTML=`<a class="brand" href="${en?'#en':'#pt'}" id="brand"><img src="mark.svg" alt="">AI Reliability Lab</a>
 <nav>${toggle('home',t('Início','Home'),page==='home')}${toggle('work',t('Estudos','Studies'),page==='work')}${button('queue',t('Revisão','Review'))}${button('lang',en?'PT':'EN','','aria-label="'+t('English','Português')+'"')}</nav>`;
 $('main').innerHTML=page==='home'?home():comparison()+replacement()+evidence()+session();
 $('footer').innerHTML=`<b>Maria Beatriz Paschoal · ${t('Implementação com Codex','Built with Codex')}</b>
 <div class="row"><a href="../v2/${en?'#en':''}">${t('Laboratório v2','v2 lab')}</a><a href="${base}">${t('Código','Code')}</a><a href="${base}/blob/v3.0.0/CREDITS.md">${t('Créditos','Credits')}</a></div>
 <p>${t('Sem IA no navegador. As escolhas ficam nesta aba. O GitHub Pages pode registrar o IP da visita. Os modelos foram executados localmente com documentos fictícios, sem validação em processos reais.','No AI runs in the browser. Choices stay in this tab. GitHub Pages may log the visitor’s IP address. Local models were tested on synthetic documents with no validation on real cases.')}</p>`;
 if(paired&&$('#replacement'))$('#replacement').open=true;
 if(opened&&$('#economics'))$('#economics').open=true;
 $('#notice').textContent=msg;
 if(focus)($(focus)||$('main h1')).focus();
}
function reconcile(n){
 const ids=new Set(docset().docs.slice(0,n).map(d=>d.id));
 if(ids.size!==n||n>total())throw new Error('duplicate or missing request');
 s.count=ids.size;s.log.push({event:n===total()?'reconciled':'paused',count:s.count});
 s.decision='';if(s.active>=s.count)s.active=firstMiss();
}
function download(){
 const eco=economy.snapshot();
 if(!eco.valid){$('#economics').open=true;$('[aria-invalid=true]')?.focus();return;}
 const payload={version:'3.0.0',synthetic:true,automation:false,...s,metrics:measure(),economy:eco,
  queue:docset().docs.slice(0,s.count).map((d,i)=>({id:d.id,lines:d.lines,expected:target(d,s.arm),runs:current().codes[i],issues:current().detail?.[i]?.issues,review:s.decisions[d.id]||'pending'}))};
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}));
 a.download='reliability-'+s.study+'-v3.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500);
 $('#notice').textContent=t('Resumo gerado nesta aba.','Summary created in this tab.');
}
document.addEventListener('change',e=>{
 const {id,value}=e.target;
 if(!['model','arm','study'].includes(id))return;
 if(id==='study')setStudy(value);
 else{s[id]=value;s.count=total();s.active=firstMiss();s.decision='';s.decisions={};s.log=[];s.role='analyst';}
 draw('#'+id,t('Comparação atualizada. Nova fila de revisão.','Comparison updated. New review queue.'));
});
document.addEventListener('input',e=>{
 if(!economy.update(e.target))return;
 if(s.decision){s.decision='';s.log.push({event:'invalidated'});}

 const box=$('#review-area .side');
 const tmp=document.createElement('div');tmp.innerHTML=session();
 box.replaceWith(tmp.querySelector('.side'));
});
document.addEventListener('click',e=>{
 const id=e.target.closest('button,#brand')?.id;
 if(!id)return;
 let focus='#'+id,msg='';
 if(id==='brand'||id==='home'){e.preventDefault();page='home';focus='h1';}
 else if(id==='reset'){s=fresh();economy.reset();page='home';focus='h1';}
 else if(id==='lang'){en=!en;history.replaceState(null,'',en?'#en':'#pt');}
 else if(['start','work','queue','review','incident','history','m07','m04'].includes(id)){
  page='work';focus='h1';
  if(id==='start')setStudy('N');
  if(id==='history')setStudy('H0');
  if(id==='queue'||id==='review')focus='#review-title';
  if(id==='incident'){setStudy('N');reconcile(12);focus='#review-title';}
  if(id==='m07'||id==='m04'){setStudy('R');s.model='qwen';s.arm='B';s.active=docset().docs.findIndex(d=>d.id===id.toUpperCase());focus='#case-title';}
 }else if(id.startsWith('lost-')){s.active=Number(id.slice(5));focus='#case-title';}
 else if(id.startsWith('case-')){s.active=Number(id.slice(5));msg=docset().docs[s.active].id+' · '+describe(current().codes[s.active][0]);}
 else if(id==='miss'){const docs=docset().docs.slice(0,s.count);const next=docs.map((d,i)=>i).filter(i=>target(docs[i],s.arm)!==current().codes[i][0]);s.active=next.find(i=>i>s.active)??next[0]??s.active;focus='#case-title';if(!next.length)msg=t('Não há divergências nesta rodada.','No mismatches in this run.');}
 else if(id==='inspect')focus='#case-title';
 else if(['analyst','approver'].includes(id)){s.role=id;}
 else if(id==='pause'&&s.role==='analyst'){s.decisions={};s.log=[];reconcile(total()/2);focus='#resume';msg=t('Nova simulação interrompida na metade.','New simulation interrupted halfway.');}
 else if(['resume','retry'].includes(id)&&s.role==='analyst'){reconcile(total());focus='#retry';msg=t('Lote completo, sem duplicatas.','Complete batch, no duplicates.');}
 else if(id==='correct'&&s.role==='analyst'){
  const d=docset().docs[s.active];s.decision='';
  if(s.decisions[d.id])delete s.decisions[d.id];
  else s.decisions[d.id]={before:current().codes[s.active][0],after:target(d,s.arm)};
  s.log.push({id:d.id,event:s.decisions[d.id]?'reviewed':'undone'});
 }else if(['fix','stop'].includes(id)&&s.role==='approver'&&s.count===total()&&economy.snapshot().valid){
  s.decision=id;s.log.push({event:'verdict',choice:id});
 }else if(id==='export'){download();return;}
 else return;
 draw(focus,msg);
});
if(!['N','R','M','L','K','J','H'].every(k=>data[k]?.docs?.length&&new Set(data[k].docs.map(d=>d.id)).size===data[k].docs.length))throw new Error('incomplete archive');
setStudy('N');
draw();
function oracle(d){
 if(!d.replay)return '';
 const r=d.replay;
 return `<div class="panel"><h3>${t('E se os fatos estivessem certos?','What if the facts were correct?')}</h3>
 <p>${t('Reaplicamos a regra ao gabarito, sem o modelo.','We reapplied the rule to the reference facts without the model.')} <b>${describe(r.raw)}</b></p>
 ${['B','I'].map(k=>`<p><b>${choice()[k]}</b> · ${r[k].length?t('Retido','Withheld')+' — '+r[k].map(warning).join(', '):t('Passou na conferência','Passed the checks')}</p>`).join('')}
 ${['M04','M22'].includes(d.id)?`<p>${t('Na linha 1, a data se refere ao documento. O controle anterior esperava uma data de prazo.','Line 1 dates the document. The previous check expected a deadline date.')}</p>`:''}</div>`;
}
function replacement(){
 if(!idStudy())return '';
 const from=s.model;
 return `<details id="replacement"><summary>${t('O que muda se eu substituir o modelo?','What if I replace the model?')}</summary>
 <p>${t('A base é','Baseline is')} ${modelName(from)} · ${choice()[s.arm]}. ${t('Cada troca usa o mesmo fluxo e os mesmos pedidos. Ganhos e perdas contam acertos completos.','Each switch uses the same workflow and requests. Gains and losses count exact matches.')}</p>
 <table><caption>${t('Comparação pareada','Paired comparison')} · ${s.count}</caption><thead><tr><th scope="col">${t('Candidato','Candidate')}</th><th scope="col">${t('Ganhos','Gains')}</th><th scope="col">${t('Perdas','Losses')}</th><th scope="col">${t('Urgências perdidas na troca','Urgencies lost by switching')}</th></tr></thead>
 <tbody>${Object.keys(docset().models).filter(m=>m!==from).map(m=>{
 const loss=[],gain=[],urgent=[];
 docset().docs.slice(0,s.count).forEach((c,i)=>{
 const b=current().codes[i][0],a=current(s.arm,m).codes[i][0];
 if(b===c.v1&&a!==c.v1)loss.push(c.id);
 if(b!==c.v1&&a===c.v1)gain.push(c.id);
 if(c.v1[1]==='U'&&b?.[1]==='U'&&a?.[1]!=='U')urgent.push(c.id);
 });
 return `<tr><th scope="row">${modelName(m)}</th><td>${gain.length}</td><td>${loss.length}</td><td>${urgent.length}${urgent.length?' · '+urgent.join(', '):''}</td></tr>`;
 }).join('')}</tbody></table>
 <p class="note">${t('Zero perdas adicionais pode significar que ambos falharam. A troca continua bloqueada.','Zero additional losses can mean both failed. Switching remains blocked.')}</p></details>`;
}
function regressions(){
 if(!idStudy())return '';
 const lost=[],reviews=[];
 let gain=0,loss=0;
 docset().docs.slice(0,s.count).forEach((d,i)=>{
 const b=current('B').codes[i][0],x=current('I').codes[i][0];
 if(b===d.v1&&x!==d.v1)loss++;
 if(b!==d.v1&&x===d.v1)gain++;
 if(d.v1[1]!== 'N' && b?.[1]===d.v1[1]&&x?.[1]!==d.v1[1]){
  (d.v1[1]==='U'?lost:reviews).push([i,d.id]);
 }
 });
 const links=items=>items.map(([i,key])=>button('lost-'+i,key)).join('');
 return `<div class="panel"><h3>${t('O que a média esconde?','What does the average hide?')}</h3>
 <p>${t('Ao passar da v2.4 para IDs, o modelo ganhou','Switching from v2.4 to IDs, the model gained')} ${gain} ${t('e perdeu','and lost')} ${loss} ${t('acertos completos.','exact matches.')}</p>
 ${lost.length?`<div class="actions"><b>${t('Urgências perdidas','Urgencies lost')}</b>${links(lost)}</div>`:''}
 ${reviews.length?`<div class="actions"><b>${t('Revisões perdidas','Reviews lost')}</b>${links(reviews)}</div>`:''}
 <p class="note">${t('Perda significa que a versão anterior reconheceu a prioridade e a nova não, inclusive por retenção. Ausência de perda não prova equivalência.','A loss means the previous version recognized the priority and the new one missed it, including holds. No loss does not establish equivalence.')}</p></div>`;
}

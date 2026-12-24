"use strict";

const copy = {
 skip: ["Pular para o conteúdo", "Skip to content"],
 "home-link": ["Início", "Start"],
 archive: ["Estudos anteriores", "Earlier studies"],
 language: ["English", "Português"],
 headline: ["O novo verificador recupera alertas importantes", "Does the new verifier recover critical warnings"],
 intro: ["Compare dois verificadores sobre a mesma resposta de IA antes de aprovar uma mudança.", "Compare two verifiers on the same AI response before approving a change."],
 purpose: ["Produto e Risco precisam saber se a troca merece um piloto. Se o analista não receber o aviso, o atendimento pode atrasar. Separar aviso e proposta ajuda o analista a priorizar a conferência sem liberar uma decisão incompleta.", "Product and Risk teams use the comparison to decide if the change deserves a pilot. If the analyst misses the warning, the response may be late. Separating the warning from the proposal helps analysts prioritize review while keeping an incomplete proposal on hold."],
 compare: ["Comparar avisos", "Compare warnings"],
 scope: ["Pedidos fictícios. Respostas medidas com modelos locais. Simulação sem inferência no navegador e sem serviços pagos.", "Fictional requests. Responses measured on local models. Browser replay runs without inference or paid services."],
 example: ["Regressão conhecida · N04", "Known regression · N04"],
 "example-title": ["Mesmo pedido, dois verificadores", "Same request, two verifiers"],
 "example-before": ["Proposta bloqueada. O aviso some junto.", "Proposal held. The warning is lost."],
 "example-after": ["O aviso pode chegar com a linha de origem. A proposta pode continuar retida.", "The warning can reach the analyst with its source line. The proposal can stay on hold."],
 "bench-title": ["Compare o caso e decida", "Compare the case and decide"],
 "bench-note": ["Os dois fluxos reaproveitam uma resposta registrada. As métricas mudam com a amostra e o modelo.", "Both flows reuse one recorded response. Metrics change with the sample and model."],
 critical: ["Abrir caso crítico", "Open critical case"],
 sample: ["Amostra", "Sample"],
 model: ["Modelo local", "Local model"],
 request: ["Caso", "Case"],
 source: ["Pedido e evidência", "Request and evidence"],
 "source-note": ["Linhas originais em português. O destaque indica a linha escolhida pela v3.1. Confira se ela justifica o aviso.", "Original lines in Portuguese. The highlight shows the line selected by v3.1. Check whether it supports the warning."],
 raw: ["Proposta a partir da resposta da IA", "Proposal derived from the AI response"],
 gold: ["Gabarito independente", "Independent reference"],
 prior: ["v3.0 · Proposta e aviso juntos", "v3.0 · Combined proposal and warning"],
 proposal: ["v3.1 · Proposta após conferência", "v3.1 · Proposal after checks"],
 alert: ["v3.1 · Aviso separado", "v3.1 · Separate warning"],
 reason: ["Regra e motivo · política 1.1", "Rule and reason · policy 1.1"],
 issues: ["Inconsistências do verificador", "Verifier discrepancies"],
 simulation: ["Decisão de piloto · simulação", "Pilot decision · simulation"],
 veto: ["Todo pedido vai ao analista. A decisão abaixo vale para o piloto simulado. A execução automática permanece vetada.", "Every request goes to an analyst. The decision below applies to the simulated pilot. Automatic execution stays blocked."],
 role: ["Papel fictício", "Fictional role"],
 pause: ["Interromper", "Pause"],
 resume: ["Retomar", "Resume"],
 decision: ["Próximo passo do piloto", "Next step for the pilot"],
 decide: ["Registrar decisão", "Record decision"],
 export: ["Exportar JSON", "Export JSON"],
 reset: ["Reiniciar", "Reset"],
 metrics: ["O que mudou na amostra", "What changed in the sample"],
 economy: ["Premissas de revisão humana", "Human review assumptions"],
 "economy-note": ["Projeção hipotética em reais. Volume × minutos por pedido ÷ 60 × custo por hora. Ambos os fluxos exigem revisão. A projeção não mede economia, energia ou infraestrutura.", "Hypothetical estimate in Brazilian reais. Volume × minutes per request ÷ 60 × hourly cost. Both flows require review. The estimate excludes measured savings, energy and infrastructure."],
 monthly: ["Pedidos por mês", "Requests per month"],
 minutes: ["Minutos por revisão", "Minutes per review"],
 rate: ["Custo da hora (R$)", "Hourly cost (R$)"],
 "footer-note": ["Estudo local com dados sintéticos", "Local study with synthetic data"],
 code: ["Código, métodos e créditos", "Code, methods and credits"]
};

const samples = {
 P: ["P · Reserva sintética", "P · Synthetic holdout"],
 M: ["M · Regressão conhecida", "M · Known regression"],
 N: ["N · Regressão conhecida", "N · Known regression"]
};

const notes = {
 P: ["P foi reservado antes dos ajustes. Os denominadores usam casos, com um resultado por caso e modelo. A estabilidade compara três sementes.", "P was held out before changes. Counts use cases, with one result per case and model. Stability compares three seeds."],
 M: ["M é regressão conhecida, rodada histórica com semente 71. Use M04 e M22 para datas incidentais e M07 para prazo invalidado.", "M is known regression evidence from historical seed 71. Use M04 and M22 for incidental dates and M07 for an invalidated deadline."],
 N: ["N é regressão conhecida, rodada histórica com semente 71. Inclui urgências e revisões obrigatórias já investigadas.", "N is known regression evidence from historical seed 71. It includes urgent cases and mandatory reviews previously investigated."]
};

const reasons = {
 due: ["P2/P3 · Prazo ativo até 10/06/2026, data de referência. Confira a linha indicada.", "P2/P3 · Active deadline on or before June 10, 2026, the reference date. Check the cited line."],
 later: ["P2 · Prazo ativo posterior ao dia de referência.", "P2 · Active deadline after the reference date."],
 conflict: ["P4 · Prazos ativos incompatíveis. Encaminhe para revisão.", "P4 · Conflicting active deadlines. Refer for review."],
 uncertain: ["P4 · Prazo ausente, ambíguo ou insuficientemente sustentado. Encaminhe para revisão.", "P4 · Missing, ambiguous or unsupported deadline. Refer for review."],
 only_discarded: ["P4 · Só há prazo invalidado. Encaminhe para revisão.", "P4 · Only an invalidated deadline is present. Refer for review."],
 no_supported_alert: ["P2/P4 · Não há urgência ou revisão obrigatória sustentada pelas linhas para emitir aviso.", "P2/P4 · The lines support no urgent or mandatory review warning."],
 invalid_input: ["P5 · Entrada inválida. Proposta retida e caso encaminhado ao analista.", "P5 · Invalid input. Proposal held and case sent to an analyst."]
};

const faults = {
 request: ["pedido sem comprovação", "unverified request"],
 multiple: ["múltiplas datas", "multiple dates"],
 calendar: ["data inválida", "invalid date"],
 cancelled: ["cancelamento divergente", "cancellation mismatch"],
 active: ["prazo ativo divergente", "active deadline mismatch"],
 amended: ["alteração divergente", "amendment mismatch"],
 incidental: ["data incidental", "incidental date"],
 ignored: ["prazo ignorado", "ignored deadline"],
 missing: ["falta data", "missing date"],
 routine: ["rotina sem evidência", "unsupported routine"],
 invalid_input: ["entrada inválida", "invalid input"]
};

const roles = {analyst:["Analista","Analyst"],approver:["Aprovador","Approver"]};
const decisions = {correct:["Corrigir e retestar","Correct and retest"],hold:["Interromper o piloto","Stop the pilot"],expand:["Ampliar o piloto · bloqueado","Expand the pilot · blocked"]};
const $ = id => document.getElementById(id);
const english = () => location.hash === "#en";
const tr = (pt,en) => english() ? en : pt;
const local = pair => tr(...pair);
const noData = () => tr("Sem casos nesta seleção.", "No cases in this selection.");
const none = () => tr("Nenhum", "None");
const data = typeof study === "undefined" ? null : study;
const initial = {sample:"P",model:"qwen",request:"",role:"analyst",decision:"correct"};
const saved = new Map();
const paused = new Set();
let done = "";
let notice = "";
let pick = {...initial};

function recordKey() {
 return [pick.sample,pick.model,pick.request].join("/");
}

function rows() {
 return data?.[pick.sample]?.[pick.model] ?? [];
}

function row() {
 return rows().find(item => item.id === pick.request);
}

function options(id, values) {
 for (const choice of $(id).options) choice.textContent = local(values[choice.value]);
}

function translate() {
 document.documentElement.lang = tr("pt-BR","en");
 document.querySelector("nav").setAttribute("aria-label",tr("Navegação","Navigation"));
 for (const node of document.querySelectorAll("a[id], button[id], p[id], h1[id], h2[id], span[id]")) {
  if (copy[node.id]) node.textContent = local(copy[node.id]);
  if (node.id === "headline") { const mark = document.createElement("span"); mark.textContent = "?"; node.append(mark); }
 }
 for (const node of document.querySelectorAll("[data-copy]")) node.textContent = local(copy[node.dataset.copy]);
 $("archive").href = "../v3/" + (english() ? "#en" : "");
 $("language").lang = tr("en","pt-BR");
 options("sample",samples);
 options("role",roles);
 options("decision",decisions);
 $("loading").textContent = tr("Não foi possível carregar as evidências. Recarregue a página ou abra Estudos anteriores.", "Evidence could not be loaded. Reload the page or open Earlier studies.");
 $("loading").hidden = Boolean(data);
 if (!$("workbench").hidden) render();
}

function meaning(code) {
 if (!code) return none();
 const label = {U:tr("Urgência","Urgent"),R:tr("Revisão obrigatória","Mandatory review"),N:tr("Não urgente","Not urgent")};
 const kind = {A:tr("Acesso","Access"),C:tr("Cópia","Copy")};
 const match = /^([AC]?)([URN])(\d+)$/.exec(code);
 if (!match) return code;
 const [,type,priority,line] = match;
 return [code,kind[type],label[priority],tr("linha ","line ") + line].filter(Boolean).join(" · ");
}

function describeFault(value) {
 const [,key,line] = /^(.*?)(\d*)$/.exec(value);
 return local(faults[key] ?? [key,key]) + (line ? tr(" · linha "," · line ") + line : "");
}

function renderRecord(item) {
 const list = $("lines");
 list.replaceChildren();
 $("comparison").hidden = !item;
 $("request-source").textContent = item?.request
  ? tr("P1 · Linha do pedido indicada pela IA: ","P1 · Request line identified by the AI: ") + item.request
  : "";
 if (!item) return;
 const highlight = Number(item.alert?.slice(1));
 item.lines.forEach((line,index) => {
  const li = document.createElement("li");
  li.textContent = line;
  if (index + 1 === highlight) li.className = "highlight";
  list.append(li);
 });
 $("raw").textContent = meaning(item.raw);
 $("gold").textContent = meaning(item.gold);
 $("before").textContent = item.before ? meaning(item.before) : tr("Proposta e aviso retidos","Proposal and warning held");
 $("after").textContent = item.after ? meaning(item.after) : tr("Proposta retida","Proposal held");
 $("alert").textContent = meaning(item.alert);
 if (item.alert && item.alert !== item.gold.slice(1)) {
  $("alert").textContent += tr(" · Aviso ou linha diverge do gabarito", " · Warning or line differs from the reference");
 }
 $("reason").textContent = local(reasons[item.why] ?? [none(),none()]);
 $("issues").textContent = item.issues.map(describeFault).join(" / ") || none();
}

function isWarning(code) {
 return code && /^[UR]\d+$/.test(code);
}

function scored(items, priority, alarm) {
 const positives = items.filter(x => x.gold?.[1] === priority);
 const correct = positives.filter(x => alarm(x) === x.gold.slice(1)).length;
 const incorrect = items.filter(x => alarm(x)?.[0] === priority && alarm(x) !== x.gold?.slice(1)).length;
 return {recall: correct + "/" + positives.length, incorrect: incorrect + "/" + items.length};
}

function renderMetrics(items) {
 const root = $("metrics");
 root.replaceChildren();
 $("metrics-note").hidden = !items.length;
 if (!items.length) {
  root.textContent = noData();
  return;
 }
 const before = x => x.before?.slice(1);
 const after = x => x.alert;
 const [u0,u1] = [scored(items,"U",before),scored(items,"U",after)];
 const [r0,r1] = [scored(items,"R",before),scored(items,"R",after)];
 const tally = pred => items.filter(pred).length + "/" + items.length;
 const missedUrgency = alarm => items.filter(x => x.gold?.[1] === "U" && x.gold.slice(1) !== alarm(x));
 const newlyMissed = missedUrgency(after).filter(x => before(x) === x.gold.slice(1));
 const recovered = missedUrgency(before).filter(x => after(x) === x.gold.slice(1));
 const measured = items.filter(x => Number.isFinite(x.ms));
 const timing = measured.length ? (measured.reduce((sum,x) => sum + x.ms,0) / measured.length / 1000).toLocaleString(document.documentElement.lang,{maximumFractionDigits:2}) : null;
 $("metrics-note").textContent = tr(
  "O gabarito exige prioridade e linha certas. Denominador zero indica ausência de casos aplicáveis. Urgências recuperadas: ",
  "The reference requires the correct priority and line. A zero denominator means no applicable cases. Urgent warnings recovered: "
 ) + (recovered.map(x => x.id).join(", ") || none()) + tr(". Novas perdas: ", ". Newly missed: ") + (newlyMissed.map(x => x.id).join(", ") || none()) + ".";
 const matrix = [
  [tr("Urgências com linha certa","Urgent warnings on correct line"),u0.recall,u1.recall],
  [tr("Revisões obrigatórias com linha certa","Mandatory reviews on correct line"),r0.recall,r1.recall],
  [tr("Urgências incorretas","Incorrect urgent warnings"),u0.incorrect,u1.incorrect],
  [tr("Revisões incorretas","Incorrect review warnings"),r0.incorrect,r1.incorrect],
  [tr("Propostas completas corretas","Correct complete proposals"),tally(x=>x.before===x.gold),tally(x=>x.after===x.gold)],
  [tr("Propostas retidas","Proposals held"),tally(x=>!x.before),tally(x=>!x.after)],
  [tr("Pedidos com revisão humana","Requests with human review"),tally(()=>true),tally(()=>true)]
 ];
 if (items.some(x => typeof x.stable === "boolean")) {
  matrix.push([tr("Resultados estáveis em três sementes","Results stable across three seeds"),tally(x=>x.stableBefore===true),tally(x=>x.stable===true)]);
 }
 const table = document.createElement("table");
 const head = table.createTHead().insertRow();
 for (const label of [tr("Medida","Measure"),"v3.0","v3.1"]) {
  const cell = document.createElement("th");
  cell.scope = "col";
  cell.textContent = label;
  head.append(cell);
 }
 const body = table.createTBody();
 for (const [label,older,newer] of matrix) {
  const line = body.insertRow();
  const heading = document.createElement("th");
  heading.scope = "row";
  heading.textContent = label;
  line.append(heading);
  line.insertCell().textContent = older;
  line.insertCell().textContent = newer;
 }
 root.append(table);
 const timingText = document.createElement("p");
 timingText.textContent = timing === null ? tr(
  "Tempo e estabilidade não comparáveis nesta regressão histórica.",
  "Timing and stability are unavailable for this historical regression."
 ) : tr(
  "Inferência compartilhada: " + timing + " s em média nos " + measured.length + " casos com medição. O tempo adicional do verificador não está incluído.",
  "Shared inference: " + timing + " s on average across " + measured.length + " cases with timing. Added verifier time is excluded."
 );
 root.append(timingText);
}

function renderWorkflow() {
 const key = recordKey();
 const stopped = paused.has(key);
 const history = saved.get(key) ?? {};
 const approval = pick.role === "approver";
 $("pause").disabled = !row() || stopped;
 $("resume").disabled = !stopped;
 $("decide").disabled = !row() || stopped || pick.decision === "expand" || Boolean(history[pick.role]) || (approval && !history.analyst);
 $("decision").disabled = $("decide").disabled;
 const log = [history.analyst && tr("Analista", "Analyst") + " · " + local(decisions[history.analyst]),
  history.approver && tr("Aprovador", "Approver") + " · " + local(decisions[history.approver])].filter(Boolean);
 const messages = {
  resumed: tr("Retomado com o histórico preservado.", "Resumed with history preserved."),
  recorded: tr("Decisão registrada.", "Decision recorded."),
  reset: tr("Simulação reiniciada.", "Simulation reset."),
  exported: tr("O arquivo JSON foi preparado para download.", "The JSON file is ready to download.")
 };
 const state = stopped ? tr("Interrompido. Retome para registrar uma decisão.", "Paused. Resume to record a decision.")
  : approval && !history.analyst ? tr("A recomendação do analista é necessária para o aprovador.", "The approver needs the analyst recommendation.")
  : tr("Revisão humana obrigatória. Automação vetada.", "Human review required. Automation blocked.");
 const message = [messages[notice],state,...log].filter(Boolean).join(" ");
 if (done !== message) {
  $("status").textContent = row() ? message : noData();
  done = row() ? message : "";
 }
}

function render() {
 for (const name of ["sample","model","role","decision"]) $(name).value = pick[name];
 const items = rows();
 if (!row()) pick.request = items[0]?.id ?? "";
 const cases = $("request");
 cases.replaceChildren(...items.map(({id}) => new Option(id,id)));
 cases.value = pick.request;
 cases.disabled = !items.length;
 $("critical").disabled = !items.length;
 $("sample-note").textContent = local(notes[pick.sample]) + (items.length ? "" : " " + noData());
 renderRecord(row());
 renderWorkflow();
 renderMetrics(items);
 estimate();
}

function estimate() {
 const factors = ["volume","minutes","rate"].map($);
 let text;
 if (factors.some(input => !Number.isFinite(input.valueAsNumber) || !input.validity.valid)) {
  text = tr("Informe valores válidos para calcular a projeção.", "Enter valid values to calculate the estimate.");
 } else {
  const [volume,minutes,rate] = factors.map(input => input.valueAsNumber);
  const amount = new Intl.NumberFormat(document.documentElement.lang,{style:"currency",currency:"BRL"}).format(volume * minutes / 60 * rate);
  text = amount + tr(" por mês em revisão humana, em cada fluxo.", " per month in human review, per flow.");
 }
 $("estimate").textContent = text;
}

$("language").addEventListener("click", () => {location.hash = english() ? "" : "en";});
window.addEventListener("hashchange",translate);
for (const link of [$("home-link"),document.querySelector(".brand")]) link.addEventListener("click",event => {
 event.preventDefault();
 $("main").focus();
 $("home").scrollIntoView();
});

$("compare").disabled = !data;
$("compare").addEventListener("click",() => {
 $("workbench").hidden = false;
 render();
 $("bench-title").focus({preventScroll:true});
 $("workbench").scrollIntoView();
});
for (const id of ["sample","model","request","role","decision"]) {
 $(id).addEventListener("change",event => {
  pick[id] = event.target.value;
  notice = "";
  if (id === "decision" || id === "role") renderWorkflow();
  else render();
 });
}
$("critical").addEventListener("click",() => {
 const items = rows();
 const alertCases = items.filter(item => isWarning(item.gold?.slice(1)));
 const critical = alertCases.filter(item => item.alert !== item.before?.slice(1));
 const candidates = critical.length ? critical : alertCases;
 if (!candidates.length) {
  $("status").textContent = tr("A seleção não contém casos críticos no gabarito.", "The selection has no critical cases in the reference.");
  done = "";
  return;
 }
 const index = candidates.findIndex(x => x.id === pick.request);
 pick.request = candidates[(index + 1) % candidates.length].id;
 notice = "";
 render();
 $("request").focus();
});
$("pause").addEventListener("click",() => {
 paused.add(recordKey());
 notice = "";
 renderWorkflow();
 $("resume").focus();
});
$("resume").addEventListener("click",() => {
 paused.delete(recordKey());
 notice = "resumed";
 renderWorkflow();
 $("pause").focus();
});
$("decide").addEventListener("click",() => {
 if ($("decide").disabled) return;
 const key = recordKey();
 saved.set(key,{...saved.get(key),[pick.role]:pick.decision});
 notice = "recorded";
 renderWorkflow();
 $("status").tabIndex = -1;
 $("status").focus();
});
$("reset").addEventListener("click",() => {
 saved.clear();
 paused.clear();
 pick = {...initial};
 $("volume").value = 100;
 $("minutes").value = 5;
 $("rate").value = 60;
 notice = "reset";
 render();
 $("sample").focus();
});
$("export").addEventListener("click",() => {
 const item = row();
 if (!item) return;
 const report = {
  version:"3.1",
  data:"synthetic",
  selection:pick,
  evidence:item,
  automatic:false,
  humanReview:true,
  paused:[...paused],
  simulationDecisions:Object.fromEntries(saved),
  hypotheticalMonthlyReview:{
   requests:$("volume").valueAsNumber,
   minutesPerRequest:$("minutes").valueAsNumber,
   hourlyBRL:$("rate").valueAsNumber
  }
 };
 const file = URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:"application/json"}));
 const link = document.createElement("a");
 link.href = file;
 link.download = "ai-reliability-lab-v3-1.json";
 link.click();
 window.setTimeout(()=>URL.revokeObjectURL(file),1000);
 notice = "exported";
 renderWorkflow();
});
for (const id of ["volume","minutes","rate"]) $(id).addEventListener("input",estimate);
translate();

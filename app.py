"""Onda interface for the local, deterministic v1 comparison."""

from base64 import b64encode
from hashlib import sha256
from html import escape
import json
from pathlib import Path
from statistics import median
from time import perf_counter_ns

import streamlit as st

from rules import extract


ROOT = Path(__file__).resolve().parent
FIELDS = ("urgent", "action", "quote")
ACTIONS = {"bloqueio": "Block access", "entrega": "Deliver", "revisão": "Review"}
CENTS = {"A": 10, "B": 4, "C": 8}
IMPRINTS = {
    "cases.json": "41f6696cb86e628a47cb951ae500fcb30cd2b4961352013dfd80f583c41d9440",
    "gold.json": "0b23e86ce8313384aff8dcf28173deb99b6c8b35fff1f7df3131afe15ccebc2e",
}
SPLITS = {"T": 10, "D": 5, "R": 5}
COLORS = ("#eb215c", "#fc7115", "#ffbb05", "#03a366", "#1665dc", "#8037cd")
STYLE = """
<style>
.onda-brand {display:flex; gap:12px; align-items:center; font-weight:800; font-size:1rem}
.onda-brand img {width:34px; height:auto}
.onda-cover {display:grid; grid-template-columns:minmax(0,3fr) minmax(0,2fr);
  gap:24px; align-items:center; padding:1.75rem 0 1rem}
.onda-cover h1 {font:800 clamp(2rem,4.2vw,3.7rem)/1.05 "Arial Rounded MT Bold",
  "Avenir Next", Arial, sans-serif; letter-spacing:-.025em; margin:0 0 1rem}
.onda-cover h1 span {color:#b81744}
.onda-cover p {max-width:52ch; margin:0; font:1rem/1.5 Arial,sans-serif}
.onda-cover img {width:100%; height:auto}
.onda-review {padding:1.2rem 1.4rem; border-radius:2rem 2rem 2rem .25rem;
  background:#18203a; color:#faf6e9; margin:.7rem 0}
.onda-review strong {display:block; margin-bottom:.3rem; font-size:1.15rem}
.onda-review p {margin:0}
.onda-footer {border-top:1px solid #18203a45; margin:2.2rem 0 .2rem; padding:1rem 0;
  color:#555969; font-size:.88rem; line-height:1.5}
.onda-ribbon {display:flex; height:5px; width:80px; margin-bottom:.55rem}
.onda-ribbon span {flex:1}
.onda-source {border-left:4px solid #18203a; padding:.75rem 1rem; margin:.75rem 0;
  background:#fffdf7; font:1.13rem/1.5 Georgia,serif; overflow-wrap:anywhere}
.onda-source mark {background:#ffe075;color:#18203a}
main button {min-height:44px !important}
main [role="radiogroup"] label {min-height:44px}
button:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible {
  outline:3px solid #1665dc !important; outline-offset:3px
}
@media(max-width:650px) {
  .onda-cover {grid-template-columns:1fr; gap:8px}
  .onda-cover img {order:-1; width:min(72%,260px)}
}
</style>
"""


def tr(pt, en):
    return en if st.session_state.get("lang") == "EN" else pt


def localized_key(name):
    return name + "_" + st.session_state["lang"]


def keep_language_state():
    current = st.session_state["lang"]
    previous = "EN" if current == "PT" else "PT"
    for name in ("page", "split", "selected_case", "new_urgency", "approval_option"):
        old_key = name + "_" + previous
        if old_key in st.session_state:
            st.session_state[localized_key(name)] = st.session_state[old_key]


def svg_image(content):
    encoded = b64encode(content).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{encoded}" alt="" aria-hidden="true">'


def load_inputs():
    contents = {}
    for filename, expected in IMPRINTS.items():
        data = (ROOT / filename).read_bytes()
        if sha256(data).hexdigest() != expected:
            raise ValueError("Dataset checksum mismatch")
        contents[filename] = json.loads(data)
    cases, labels = contents["cases.json"], contents["gold.json"]
    ids = {f"{split}{number:02}" for split, size in SPLITS.items() for number in range(1, size + 1)}
    if len(cases) != len(ids) or {case["id"] for case in cases} != ids or set(labels) != ids:
        raise ValueError("Dataset IDs do not match the frozen split")
    for case in cases:
        truth = labels[case["id"]]
        if (
            set(truth) != set(FIELDS)
            or type(truth["urgent"]) is not bool
            or truth["action"] not in ACTIONS
            or not isinstance(case["text"], str)
            or not 0 < len(case["text"]) <= 500
            or not truth["quote"]
            or truth["quote"] not in case["text"]
        ):
            raise ValueError("Invalid source or label")
    return cases, labels


def compare(cases, labels, split, version):
    records = []
    elapsed = {"A": [], version: []}
    versions = ("A", version)
    for index, case in enumerate(row for row in cases if row["id"].startswith(split)):
        truth = labels[case["id"]]
        outputs = {}
        for name in (versions if index % 2 == 0 else versions[::-1]):
            started = perf_counter_ns()
            outputs[name] = extract(case["text"], name)
            elapsed[name].append(perf_counter_ns() - started)
        field_errors = {name: [field for field in FIELDS if outputs[name][field] != truth[field]]
                        for name in versions}
        records.append({"id": case["id"], "source": case["text"], "label": truth,
                        "outputs": outputs, "field_errors": field_errors})

    count = len(records)
    urgent_count = sum(item["label"]["urgent"] for item in records)
    metrics = {}
    for name in versions:
        errors = {field: 0 for field in FIELDS}
        tp = fp = absent_quote = 0
        critical = []
        for item in records:
            expected = item["label"]
            output = item["outputs"][name]
            tp += expected["urgent"] and output["urgent"] is True
            fp += not expected["urgent"] and output["urgent"] is True
            for field in FIELDS:
                errors[field] += output[field] != expected[field]
            absent_quote += not output["quote"] or output["quote"] not in item["source"]
            if expected["urgent"] and (
                output["urgent"] is not True or output["quote"] != expected["quote"]
            ):
                critical.append(item["id"])
        metrics[name] = {
            "count": count, "urgent_count": urgent_count, "urgent_detected": tp,
            "false_positive": fp, "false_negative": urgent_count - tp, "errors": errors,
            "bad_or_missing_quote": absent_quote, "critical_case_ids": critical,
            "estimated_cost_cents": count * CENTS[name],
            "median_rule_ms": median(elapsed[name]) / 1_000_000 if count else None,
            "latency_samples": count,
        }
    return {
        "schema": "ai-reliability-lab/1", "simulation": True,
        "split": split, "reference": "A", "candidate": version,
        "source_digests": IMPRINTS, "metrics": metrics,
        "technical_veto": bool(metrics[version]["critical_case_ids"]) or not urgent_count,
        "paired_urgency_changes": {
            "corrected": sum("urgent" in item["field_errors"]["A"] and
                             "urgent" not in item["field_errors"][version] for item in records),
            "regressed": sum("urgent" not in item["field_errors"]["A"] and
                             "urgent" in item["field_errors"][version] for item in records),
        },
        "cases": records,
    }


def status_line(message, detail):
    st.html(
        '<div class="onda-review" role="status"><strong>' + escape(message) + '</strong><p>'
        + escape(detail) + '</p></div>'
    )


def footer():
    note = tr("Pedidos jurídicos fictícios. Execução local no Streamlit.", "Fictional legal requests. Runs locally in Streamlit.")
    cells = "".join(f'<span style="background:{color}"></span>' for color in COLORS)
    st.html(f'<footer class="onda-footer"><div class="onda-ribbon" aria-hidden="true">{cells}</div>'
            f'Maria Beatriz Paschoal · {escape(note)}</footer>')


def show_intro():
    curves = "".join(
        f'<path d="M8 {39 + i*8} C83 {39+i*8},97 140,150 140 S230 {41+i*8},300 {41+i*8}" '
        f'fill="none" stroke="{color}" stroke-width="4" stroke-linecap="round"/>'
        for i, color in enumerate(COLORS)
    )
    title = tr("Uma urgência fora da média", "An urgent case the average hides")
    lead = tr(
        "Compare duas extrações dos mesmos dez pedidos jurídicos fictícios. Confira o trecho "
        "que sinaliza a urgência e decida se a atualização deve voltar para correção.",
        "Compare two extractions from the same ten fictional legal requests. Check the passage "
        "that signals urgency and decide whether the update needs revision.",
    )
    curve_image = svg_image(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 310 155">{curves}</svg>'.encode())
    st.html(f'<section class="onda-cover"><div><h1>{escape(title)}<span>.</span></h1><p>{escape(lead)}</p></div>'
            f'{curve_image}</section>')
    st.button(tr("Comparar A e B no teste reservado", "Compare A and B on the held-out set"),
              type="primary", on_click=launch_example, key="launch")
    with st.expander(tr("Como usar e o que fica no computador", "How to use the lab and what stays on your computer")):
        st.write(tr(
            "O avaliador confere os erros com o pedido original. O aprovador usa o resultado para decidir "
            "se a versão candidata segue para outro ensaio. Este laboratório executa regras em Python. "
            "As citações mantêm o original em português. O custo é hipotético. O estado fica na sessão local "
            "e o resumo pode ser salvo como JSON.",
            "The evaluator checks errors against the original request. The approver uses the result to decide "
            "whether the candidate moves to another trial. This lab runs Python rules. Quotes preserve the "
            "original Portuguese. Costs are hypothetical. State lives in the local session and the summary "
            "can be saved as JSON.",
        ))
        st.markdown(tr(
            "[Código, método e créditos](https://github.com/mbpaschoal/ai-reliability-lab)",
            "[Code, method and credits](https://github.com/mbpaschoal/ai-reliability-lab)",
        ))


def clear_review():
    for key in ("run", "corrections", "decision"):
        st.session_state.pop(key, None)
    for lang in ("PT", "EN"):
        for name in ("selected_case", "new_urgency", "approval_option"):
            st.session_state.pop(name + "_" + lang, None)


def reset_run():
    clear_review()
    for key in ("split_PT", "split_EN", "version", "empty_error"):
        st.session_state.pop(key, None)
    st.session_state[localized_key("page")] = "home"


def launch_example():
    clear_review()
    st.session_state[localized_key("split")] = "T"
    st.session_state["version"] = "B"
    st.session_state[localized_key("page")] = "workspace"
    st.session_state["auto_run"] = True


def ratio(num, denominator):
    if not denominator:
        return tr("Sem denominador (0)", "No denominator (0)")
    return f"{num}/{denominator}"


def money(cents):
    value = f"{cents / 100:.2f}"
    return f"R$ {value}" if st.session_state["lang"] == "EN" else f"R$ {value.replace('.', ',')}"


def result_panel(result):
    st.subheader(tr("Resultado nos mesmos pedidos", "Results on the same requests"))
    candidate = result["candidate"]
    metrics = result["metrics"]
    count = metrics["A"]["count"]
    table = {}
    for name in ("A", candidate):
        m = metrics[name]
        table[name] = {
            tr("Classificações de urgência corretas", "Correct urgency classifications"): ratio(count - m["errors"]["urgent"], count),
            tr("Urgências detectadas", "Urgent requests detected"): ratio(m["urgent_detected"], m["urgent_count"]),
            tr("Alarmes falsos / pedidos sem urgência", "False alarms / non-urgent requests"): ratio(m["false_positive"], count - m["urgent_count"]),
            tr("Ação incorreta / pedidos", "Wrong action / requests"): ratio(m["errors"]["action"], count),
            tr("Trecho decisivo incorreto / pedidos", "Wrong evidence passage / requests"): ratio(m["errors"]["quote"], count),
            tr("Campos errados / campos avaliados", "Wrong fields / fields checked"): ratio(sum(m["errors"].values()), count * len(FIELDS)),
            tr("Custo hipotético do lote", "Hypothetical batch cost"): money(m["estimated_cost_cents"]),
            tr("Mediana da regra local em ms", "Median local rule time in ms"): f'{m["median_rule_ms"]:.4f} (n={m["latency_samples"]})',
        }
    st.table(table)
    changes = result["paired_urgency_changes"]
    fixed, lost = changes["corrected"], changes["regressed"]
    st.write(tr(f"Classificações de urgência caso a caso · correções {fixed} · novos erros {lost}",
                f"Case-by-case urgency classification · fixes {fixed} · new errors {lost}"))
    st.caption(tr(
        "O custo supõe R$ 0,10 por pedido em A, R$ 0,04 em B e R$ 0,08 em C. "
        "O cronômetro mede só a função local em Python, uma vez por pedido e versão.",
        "The estimate assumes BRL 0.10 per request in A, BRL 0.04 in B and BRL 0.08 in C. "
        "The timer measures only the local Python rule, once per request and version.",
    ))


def render_value(field, value):
    if value is None:
        return tr("Ausente", "Missing")
    if field == "urgent":
        return tr("Urgente", "Urgent") if value else tr("Sem urgência", "Non-urgent")
    if field == "action":
        return value.capitalize() if st.session_state["lang"] == "PT" else ACTIONS[value]
    return value


def review_case(result):
    st.subheader(tr("Conferir um pedido na fonte", "Check a request against the source"))
    case_map = {item["id"]: item for item in result["cases"]}
    candidate = result["candidate"]
    critical = result["metrics"][candidate]["critical_case_ids"]
    case_ids = critical + [case_id for case_id in case_map if case_id not in critical]
    critical_label = tr("falha crítica", "critical failure")
    selected = st.selectbox(tr("Pedido fictício", "Fictional request"), case_ids,
                            format_func=lambda case_id: (
                                f"{case_id} · {critical_label}" if case_id in critical else case_id),
                            key=localized_key("selected_case"),
                            on_change=lambda: st.session_state.pop(localized_key("new_urgency"), None))
    record = case_map[selected]
    expected = record["label"]
    quote = expected["quote"]
    prefix, _, suffix = record["source"].partition(quote)
    st.html(f'<blockquote lang="pt-BR" class="onda-source">{escape(prefix)}'
            f'<mark>{escape(quote)}</mark>{escape(suffix)}</blockquote>')
    field_names = {
        "urgent": tr("Urgência", "Urgency"), "action": tr("Ação pedida", "Requested action"),
        "quote": tr("Trecho decisivo em PT", "Evidence passage in PT"),
    }
    st.table({
        tr("Campo", "Field"): list(field_names.values()),
        tr("Gabarito", "Answer key"): [render_value(key, expected[key]) for key in FIELDS],
        **{name: [render_value(key, record["outputs"][name][key]) for key in FIELDS] for name in ("A", candidate)},
    })
    st.caption(tr("O gabarito independente marca a frase decisiva no texto sintético.", "The independent answer key marks the decisive sentence in the synthetic text."))

    corrections = st.session_state.setdefault("corrections", {})
    if selected in corrections:
        correction = render_value("urgent", corrections[selected]["urgent"])
        st.success(tr(f"Revisão registrada em {selected} · {correction}.",
                      f"Review recorded for {selected} · {correction}."))
    urgency_names = {value: render_value("urgent", value) for value in (True, False)}
    proposed = st.radio(tr("Urgência após revisar o trecho", "Urgency after reviewing the passage"),
                        [True, False], index=None, key=localized_key("new_urgency"),
                        format_func=urgency_names.get, horizontal=True)
    if st.button(tr("Registrar revisão humana", "Record human review"), disabled=proposed is None, key="record_review"):
        corrections[selected] = {"urgent": proposed, "evidence": quote, "matches_label": proposed is expected["urgent"]}
        st.rerun()
    if selected in corrections and not corrections[selected]["matches_label"]:
        st.warning(tr("A revisão diverge do gabarito. Confira o trecho marcado e revise a classificação.",
                      "The review disagrees with the answer key. Check the highlighted passage and review the classification."))
    st.caption(tr("A revisão é registrada separadamente. As métricas originais e o veto da versão continuam iguais.",
                  "The review is recorded separately. The original metrics and the release block stay in place."))


def release_review(result):
    candidate = result["candidate"]
    critical = result["metrics"][candidate]["critical_case_ids"]
    if critical:
        status_line(tr(f"Versão {candidate} bloqueada", f"Version {candidate} blocked"),
                    tr("Falha crítica em " + ", ".join(critical) + ". Confira o pedido e mantenha a referência.",
                       "Critical failure in " + ", ".join(critical) + ". Check the request and keep the reference."))
    elif result["technical_veto"]:
        status_line(tr("Evidência de urgência insuficiente", "Insufficient urgency evidence"),
                    tr("Use um conjunto com pedidos urgentes antes de encaminhar.", "Use a set with urgent requests before moving forward."))
    else:
        status_line(tr("Nenhuma falha crítica nesta amostra", "No critical failures in this sample"),
                    tr("A pessoa aprovadora pode encaminhar a versão a outro ensaio.",
                       "The approver can move the candidate to another trial."))
    review_case(result)
    st.subheader(tr("Decisão da pessoa aprovadora", "Approver’s decision"))
    choices = {
        "reference": tr("Manter a referência e pedir correção", "Keep the reference and request a fix"),
        "stop": tr("Interromper o ensaio", "Stop the trial"),
        "next": tr("Encaminhar para outro ensaio", "Move to another trial"),
    }
    allowed = ["reference", "stop"] if result["technical_veto"] else list(choices)
    decision = st.radio(tr("Como seguir", "What to do next"), allowed, index=None,
                        format_func=choices.get, key=localized_key("approval_option"))
    if st.button(tr("Registrar decisão", "Record decision"), disabled=decision not in allowed, key="record_decision"):
        st.session_state["decision"] = decision
    saved = st.session_state.get("decision")
    if saved in allowed:
        st.success(tr("Decisão registrada. ", "Decision recorded. ") + choices[saved])
    export = {**result, "hypothetical_brl_cents_per_case": CENTS,
              "human_reviews": st.session_state.get("corrections", {}), "human_decision": saved}
    st.download_button(tr("Baixar resultados e erros em JSON", "Download results and errors as JSON"),
                       json.dumps(export, ensure_ascii=False, indent=2),
                       file_name="ai-reliability-lab-v1.json", mime="application/json", on_click="ignore")


def workspace():
    st.title(tr("Comparar extrações", "Compare extractions"))
    st.caption(tr("Dados fictícios empacotados. Regras determinísticas executadas nesta instância local.",
                  "Packaged fictional data. Deterministic rules run in this local instance."))
    split_name = {"T": tr("Teste reservado", "Held-out test"), "D": tr("Desenvolvimento", "Development"),
                  "R": tr("Regressão", "Regression")}
    split = st.selectbox(tr("Conjunto de casos", "Case set"), list(SPLITS), format_func=split_name.get,
                         key=localized_key("split"), on_change=clear_review)
    candidate = st.selectbox(tr("Candidata a comparar com A", "Candidate to compare with A"), ["B", "C"],
                             key="version", on_change=clear_review)
    run = st.button(tr("Medir as duas versões", "Measure both versions"), type="primary", key="run_button")
    if run or st.session_state.pop("auto_run", False):
        st.session_state.pop("empty_error", None)
        clear_review()
        try:
            cases, labels = load_inputs()
            st.session_state["run"] = compare(cases, labels, split, candidate)
        except (OSError, ValueError, KeyError, TypeError):
            st.session_state["empty_error"] = True
    if st.session_state.get("empty_error"):
        st.error(tr("A amostra congelada não abriu. Restaure cases.json e gold.json da versão v1 e tente novamente. Nenhum resultado foi salvo.",
                    "The frozen sample could not be opened. Restore cases.json and gold.json from v1 and try again. No results were saved."))
    elif (result := st.session_state.get("run")) is not None:
        result_panel(result)
        release_review(result)
    else:
        st.info(tr("Escolha a candidata e meça as duas versões para abrir a comparação.",
                   "Choose a candidate and measure both versions to open the comparison."))
    st.button(tr("Reiniciar e voltar ao Início", "Reset and return home"), on_click=reset_run, key="reset")


def main():
    st.set_page_config(page_title="AI Reliability Lab · Onda", layout="wide", initial_sidebar_state="collapsed")
    mark = ROOT / "docs" / "v1" / "mark.svg"
    icon = svg_image(mark.read_bytes()) if mark.is_file() else ""
    st.html(STYLE + f'<div class="onda-brand">{icon}<span>AI Reliability Lab</span></div>')
    st.radio("Idioma / Language", ["PT", "EN"], horizontal=True, key="lang", on_change=keep_language_state)
    # These two fixed scripts add the page language to native Streamlit widgets.
    # Source passages are separately tagged pt-BR and never enter this HTML call.
    st.html(tr('<script>document.documentElement.lang="pt-BR"</script>',
               '<script>document.documentElement.lang="en"</script>'), unsafe_allow_javascript=True)
    page_names = {"home": tr("Início", "Home"), "workspace": tr("Área de trabalho", "Workspace")}
    page = st.radio(tr("Seção", "Section"), list(page_names), horizontal=True,
                    key=localized_key("page"), format_func=page_names.get)
    if page == "home":
        show_intro()
    else:
        workspace()
    footer()


if __name__ == "__main__":
    main()

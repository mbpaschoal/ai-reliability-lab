/* Monthly economic assumptions for the synthetic pilot. State stays in this page. */
const economy = (() => {
  const profiles = {internal: 300, provider: 1500};
  const fields = {
    volume: [0, 100000, 1, 'Pedidos elegíveis/mês', 'Eligible requests/month'],
    adoption: [0, 100, 0.1, 'Adesão (%)', 'Adoption (%)'],
    minutes: [-60, 60, 0.1, 'Minutos líquidos poupados por pedido', 'Net minutes saved per request'],
    hourly: [0, 1000, 0.01, 'Custo da hora de trabalho (R$)', 'Hourly labour cost (BRL)'],
    conversion: [0, 100, 0.1, 'Capacidade convertida em benefício (%)', 'Capacity converted to benefit (%)'],
    months: [1, 36, 1, 'Horizonte (meses)', 'Horizon (months)'],
    initial: [0, 1000000, 0.01, 'Implantação, integração e treinamento (R$)', 'Setup, integration and training (BRL)'],
    recurring: [0, 1000000, 0.01, 'Operação, supervisão e suporte (R$/mês)', 'Operations, oversight and support (BRL/month)'],
  };
  const defaults = {
    profile: 'internal', volume: 300, adoption: 50, minutes: 2, hourly: 120,
    conversion: 50, months: 6, initial: 400, recurring: 200,
  };
  let assumptions = {...defaults};
  let english = false;

  function numberValue(raw, key) {
    const [min, max, step] = fields[key];
    if (raw === '' || raw == null) return null;
    const value = Number(raw);
    const scaled = value / step;
    if (!Number.isFinite(value) || value < min || value > max ||
        Math.abs(scaled - Math.round(scaled)) > 0.000001) return null;
    return value;
  }

  function calculate(input, adoption, minutes) {
    const hours = input.volume * (adoption / 100) * minutes / 60 * input.months;
    const capacity = hours * input.hourly;
    // Additional labour is counted in full. Conversion applies only to freed capacity.
    const benefit = capacity >= 0 ? capacity * (input.conversion / 100) : capacity;
    const cost = input.initial + input.recurring * input.months;
    const net = benefit - cost;
    const monthlyNet = benefit / input.months - input.recurring;
    const payback = input.initial === 0 && monthlyNet >= 0 ? 0 :
      (monthlyNet > 0 ? input.initial / monthlyNet : null);
    return {adoption, minutes, hours, capacity, benefit, cost, net,
      roi: cost ? net / cost : null, payback};
  }

  function snapshot() {
    const invalid = Object.keys(fields).filter(key => assumptions[key] == null);
    if (invalid.length) {
      return {valid: false, net: null, assumptions: {...assumptions}, invalid, scenarios: null};
    }
    const a = assumptions;
    const scenarios = {
      conservative: calculate(a, a.adoption * 0.5, Math.max(-60, a.minutes - 1)),
      base: calculate(a, a.adoption, a.minutes),
      optimistic: calculate(a, Math.min(100, a.adoption * 1.5), Math.min(60, a.minutes + 1)),
    };
    return {valid: true, net: scenarios.base.net, assumptions: {...a}, invalid, scenarios};
  }

  function outcomes() {
    const {valid, scenarios} = snapshot();
    if (!valid) {
      return '<p>' + (english ? 'Check the highlighted values and enter numbers within the stated ranges. The estimate is paused.' :
        'Confira os campos destacados e use valores dentro dos intervalos indicados. O cálculo está pausado.') + '</p>';
    }
    const locale = english ? 'en' : 'pt-BR';
    const money = new Intl.NumberFormat(locale, {style: 'currency', currency: 'BRL'});
    const decimal = new Intl.NumberFormat(locale, {maximumFractionDigits: 2});
    const percent = new Intl.NumberFormat(locale, {style: 'percent', maximumFractionDigits: 1});
    const names = english ? ['Conservative', 'Base', 'Optimistic'] : ['Conservador', 'Base', 'Otimista'];
    const row = (pt, en, value) => '<dt>' + (english ? en : pt) + '</dt><dd>' + value + '</dd>';
    return '<div class="grid">' + Object.values(scenarios).map((s, i) => {
      const roi = s.roi === null ? (english ? 'Undefined at zero cost' : 'Indefinido com custo zero') : percent.format(s.roi);
      const payback = s.payback === null ? (english ? 'No break-even' : 'Sem equilíbrio') : decimal.format(s.payback);
      return '<div class="panel"><h3>' + names[i] + '</h3><p class="muted">' +
        percent.format(s.adoption / 100) + (english ? ' adoption · ' : ' de adesão · ') +
        decimal.format(s.minutes) + (english ? ' net min/request' : ' min líquidos/pedido') + '</p><dl>' +
        row('Capacidade (h)', 'Capacity (h)', decimal.format(s.hours)) +
        row('Valor da capacidade', 'Value of capacity', money.format(s.capacity)) +
        row('Benefício realizável', 'Realizable benefit', money.format(s.benefit)) +
        row('Custo total', 'Total cost', money.format(s.cost)) +
        row('Saldo', 'Net balance', '<strong>' + money.format(s.net) + '</strong>') +
        row('Retorno potencial', 'Potential return', roi) +
        row('Equilíbrio (meses)', 'Break-even (months)', payback) + '</dl></div>';
    }).join('') + '</div>';
  }

  function announcement() {
    const {valid, net} = snapshot();
    if (!valid) return english ? 'Estimate paused. Check the highlighted fields.' :
      'Cálculo pausado. Confira os campos destacados.';
    const amount = new Intl.NumberFormat(english ? 'en' : 'pt-BR',
      {style: 'currency', currency: 'BRL'}).format(net);
    return (english ? 'Updated base balance. ' : 'Saldo do cenário base atualizado. ') + amount;
  }

  function render(en) {
    english = Boolean(en);
    const labels = key => fields[key][english ? 4 : 3];
    const field = ([key, [min, max, step]]) => {
      const id = 'eco-' + key;
      const invalid = assumptions[key] == null;
      return '<div><label for="' + id + '">' + labels(key) + '</label><br>' +
        '<input type="number" id="' + id + '" min="' + min + '" max="' + max +
        '" step="' + step + '" value="' + (assumptions[key] ?? '') +
        '" aria-describedby="' + id + '-range" aria-invalid="' + invalid + '" required>' +
        '<small class="muted" id="' + id + '-range"> ' + min +
        (english ? ' to ' : ' a ') + max + '</small></div>';
    };
    return '<section aria-labelledby="eco-title" class="panel">' +
      '<h2 id="eco-title">' + (english ? 'Could the pilot pay off?' : 'O piloto pode compensar?') + '</h2><p>' +
      (english ? 'Edit assumptions for two fictional operations. Include review and rework in the minutes saved.' :
        'Ajuste as premissas de duas operações fictícias. Inclua revisão e retrabalho nos minutos poupados.') +
      '</p><label for="eco-profile">' + (english ? 'Starting profile' : 'Perfil de partida') +
      '</label> <select id="eco-profile">' +
      Object.entries(profiles).map(([key, volume]) => '<option value="' + key + '"' +
        (assumptions.profile === key ? ' selected' : '') + '>' +
        (key === 'internal' ? (english ? 'In-house legal team' : 'Jurídico interno') :
          (english ? 'Legal services provider' : 'Prestadora jurídica')) +
        ' · ' + volume + (english ? '/month' : '/mês') + '</option>').join('') + '</select>' +
      '<div class="grid">' + Object.entries(fields).map(field).join('') + '</div><p class="muted">' +
      (english ? 'The conservative case halves adoption and saves one minute less. The optimistic case raises adoption by half and saves one minute more. Values stay within the field limits.' :
        'O cenário conservador usa metade da adesão e poupa um minuto a menos. O otimista aumenta a adesão pela metade e poupa um minuto a mais. Os valores respeitam os limites dos campos.') +
      '</p><p id="eco-status" role="status"></p><div id="eco-results">' + outcomes() + '</div><p class="muted">' +
      (english ? 'These are assumptions in Brazilian reais over the chosen horizon. Capacity is separate from realizable benefit. If work takes longer, the extra hours count at full cost. Recurring costs cover overhead beyond the per-request effort. No API charge was incurred. Electricity was not measured. A missed critical request still blocks expansion.' :
        'São hipóteses em reais para o horizonte escolhido. O valor da capacidade fica separado do benefício realizável. Se o trabalho demorar mais, o custo das horas adicionais entra por inteiro. O custo mensal cobre despesas que ficam fora do tempo por pedido. Sem cobrança de API. Consumo de energia não medido. Uma urgência crítica perdida bloqueia a expansão.') +
      '</p></section>';
  }

  function update(target) {
    if (!target || !target.id?.startsWith('eco-')) return false;
    const key = target.id.slice(4);
    const page = target.ownerDocument;
    if (key === 'profile' && Object.hasOwn(profiles, target.value)) {
      assumptions.profile = target.value;
      assumptions.volume = profiles[target.value];
      const volume = page.getElementById('eco-volume');
      volume.value = assumptions.volume;
      volume.setAttribute('aria-invalid', 'false');
    } else if (Object.hasOwn(fields, key)) {
      assumptions[key] = target.validity?.badInput ? null : numberValue(target.value, key);
      target.setAttribute('aria-invalid', String(assumptions[key] == null));
    } else {
      return false;
    }
    page.getElementById('eco-results').innerHTML = outcomes();
    page.getElementById('eco-status').textContent = announcement();
    return true;
  }

  function reset() {
    assumptions = {...defaults};
  }

  return Object.freeze({render, update, reset, snapshot});
})();

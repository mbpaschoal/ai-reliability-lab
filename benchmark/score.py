"""Score frozen synthetic policy experiments using Python's standard library."""

from itertools import combinations
from math import ceil, comb, isfinite
import re
from statistics import median

ARMS = ('2B', '4B', '9B', 'generic', 'structured', 'validated', 'v2')
FIELDS = ('kind', 'priority', 'line', 'all')
VALID_RESPONSE = re.compile(r'[AC][UNR][123]')
MARGIN = 0.05


def binomial_cdf(k, n, probability):
    return sum(comb(n, i) * probability**i * (1 - probability)**(n - i)
               for i in range(k + 1))


def invert_binomial_cdf(k, n, target):
    low, high = 0.0, 1.0
    for _ in range(52):
        midpoint = (low + high) / 2
        if binomial_cdf(k, n, midpoint) > target:
            low = midpoint
        else:
            high = midpoint
    return (low + high) / 2


def exact_interval(count, total):
    """Two-sided 95% Clopper–Pearson interval, conditional on binomial assumptions."""
    if not 0 <= count <= total or total < 1:
        raise ValueError('invalid binomial count')
    lower = invert_binomial_cdf(count - 1, total, 0.975) if count else 0.0
    upper = invert_binomial_cdf(count, total, 0.025) if count < total else 1.0
    return lower, upper


def paired(left, right):
    """Candidate (right) minus reference. Replicates never add observations."""
    if not left or len(left) != len(right):
        raise ValueError('paired inputs must be nonempty and equal in size')
    total = len(left)
    both = gains = losses = neither = 0
    for previous, current in zip(left, right):
        if previous and current:
            both += 1
        elif current:
            gains += 1
        elif previous:
            losses += 1
        else:
            neither += 1
    gain_low, gain_high = exact_interval(gains, total)
    loss_low, loss_high = exact_interval(losses, total)
    interval = [gain_low - loss_high, gain_high - loss_low]
    return {
        'n': total, 'both_correct': both, 'gain': gains, 'loss': losses,
        'both_wrong': neither, 'delta': (gains - losses) / total,
        'illustrative_ci90': interval, 'equivalence_margin': MARGIN,
        'interval_inside_margin': -MARGIN < interval[0] <= interval[1] < MARGIN,
    }


def decode(output):
    if not isinstance(output, str) or not VALID_RESPONSE.fullmatch(output):
        return None, None, None
    return output[0], output[1], int(output[2])


def describe(values):
    values = sorted(values)
    if not values:
        return None
    return {'n': len(values), 'median': median(values),
            'p95_nearest_rank': values[ceil(0.95 * len(values)) - 1],
            'min': values[0], 'max': values[-1]}


def select_rows(rows, key, split):
    ids = sorted(case_id for case_id in key if case_id.startswith(split))
    if not ids:
        raise ValueError(f'no labels for split {split}')
    selected = {}
    for row in rows:
        case_id = row['id']
        if not case_id.startswith(split):
            continue
        arm, rep = row['arm'], row['rep']
        descriptor = (case_id, arm, rep)
        if case_id not in key or arm not in ARMS or type(rep) is not int or not 1 <= rep <= 3:
            raise ValueError(f'invalid record key {descriptor}')
        if descriptor in selected:
            raise ValueError(f'duplicate record {descriptor}')
        for field in ('ms', 'prompt', 'generated', 'rss_bytes'):
            if field == 'rss_bytes' and field not in row:
                continue
            value = row[field]
            valid_type = type(value) in ((int, float) if field == 'ms' else (int,))
            if not valid_type or not isfinite(value) or value < 0:
                raise ValueError(f'invalid {field} in record {descriptor}')
        selected[descriptor] = row
    return ids, selected


def policy_version(arm):
    return 'v2' if arm == 'v2' else 'v1'


def score_arm(ids, key, selected, arm):
    primary_scores = {field: [] for field in FIELDS}
    missing, abstentions, stable, valid_repetitions, critical = [], [], [], [], []
    false_urgencies, wrong_lines, all_rows, primary_rows = [], [], [], []
    priority_counts = {label: {'correct': 0, 'n': 0} for label in 'UNR'}
    received = {}
    by_rule = {}
    for case_id in ids:
        expected = key[case_id]
        correct_priority = expected[policy_version(arm)]
        repetitions = [selected.get((case_id, arm, rep)) for rep in (1, 2, 3)]
        received[case_id] = decode(repetitions[0]['out'] if repetitions[0] else None)
        kind, priority, line = received[case_id]
        outputs = [decode(row['out']) if row else (None,) * 3 for row in repetitions]
        if all(row is not None for row in repetitions) and all(out[0] is not None for out in outputs):
            valid_repetitions.append(case_id)
            if outputs[0] == outputs[1] == outputs[2]:
                stable.append(case_id)
        for rep, row in enumerate(repetitions, 1):
            if row is None:
                missing.append([case_id, rep])
            else:
                all_rows.append(row)
        if repetitions[0] is not None:
            primary_rows.append(repetitions[0])
        if kind is None:
            abstentions.append(case_id)
        correct = [kind == expected['kind'], priority == correct_priority, line == expected['line']]
        for field, passed in zip(FIELDS, [*correct, all(correct)]):
            primary_scores[field].append(passed)
        rule = by_rule.setdefault(expected['rule'], {field: {'correct': 0, 'n': 0}
                                                     for field in FIELDS})
        for field, passed in zip(FIELDS, [*correct, all(correct)]):
            rule[field]['correct'] += passed
            rule[field]['n'] += 1
        priority_counts[correct_priority]['n'] += 1
        priority_counts[correct_priority]['correct'] += correct[1]
        if correct_priority in 'UR' and not correct[1]:
            critical.append(case_id)
        if correct_priority != 'U' and priority == 'U':
            false_urgencies.append(case_id)
        if not correct[2]:
            wrong_lines.append(case_id)
    total = len(ids)
    critical_repetition_losses = [
        [case_id, rep]
        for case_id in ids if key[case_id][policy_version(arm)] in 'UR'
        for rep in (1, 2, 3)
        if decode(selected.get((case_id, arm, rep), {}).get('out'))[1]
        != key[case_id][policy_version(arm)]
    ]
    invalid_repetitions = [
        [case_id, rep] for case_id in ids for rep in (1, 2, 3)
        if decode(selected.get((case_id, arm, rep), {}).get('out'))[0] is None
    ]
    return ({
        'n': total, 'fields': {field: {'correct': sum(results), 'n': total}
                              for field, results in primary_scores.items()},
        'priority': priority_counts, 'by_rule': by_rule, 'critical_misses': critical,
        'critical_repetition_losses': critical_repetition_losses,
        'false_urgencies': false_urgencies, 'wrong_line_ids': wrong_lines,
        'abstentions': abstentions, 'missing': missing, 'invalid_repetitions': invalid_repetitions,
        'critical_gate_pass': not critical_repetition_losses and not invalid_repetitions,
        'stable': {'correct': len(stable), 'n': total, 'ids': stable,
                   'valid_in_all_repetitions': len(valid_repetitions)},
        'latency_ms': describe(row['ms'] for row in primary_rows),
        'latency_ms_all': describe(row['ms'] for row in all_rows),
        'prompt_tokens': describe(row['prompt'] for row in all_rows),
        'generated_tokens': describe(row['generated'] for row in all_rows),
        'rss_bytes': describe(row['rss_bytes'] for row in all_rows if 'rss_bytes' in row),
    }, primary_scores, received)


def measure_policy(ids, key, received):
    changed = [case_id for case_id in ids if key[case_id]['v1'] != key[case_id]['v2']]
    unchanged = [case_id for case_id in ids if key[case_id]['v1'] == key[case_id]['v2']]
    old, new = received['4B'], received['v2']
    target = {i: (key[i]['kind'], key[i]['v2'], key[i]['line']) for i in unchanged}
    return {
        'changed_n': len(changed), 'unchanged_n': len(unchanged),
        'updated': [i for i in changed if new[i][1] == key[i]['v2']],
        'transition_observed': [i for i in changed if old[i][1] == key[i]['v1']
                                and new[i][1] == key[i]['v2']],
        'obsolete': [i for i in changed if new[i][1] == key[i]['v1']],
        'changed_other': [i for i in changed if new[i][1] not in (key[i]['v1'], key[i]['v2'])],
        'unchanged_regressions': [i for i in unchanged if old[i][1] == key[i]['v1']
                                  and new[i][1] != key[i]['v2']],
        'unchanged_recovered': [i for i in unchanged if old[i][1] != key[i]['v1']
                                and new[i][1] == key[i]['v2']],
        'unchanged_any_field_regressions': [i for i in unchanged if old[i] == target[i]
                                            and new[i] != target[i]],
        'unchanged_any_field_recovered': [i for i in unchanged if old[i] != target[i]
                                          and new[i] == target[i]],
    }


def report(rows, key, split='H'):
    """Return JSON-safe metrics for one split from caller-supplied in-memory data.

    Key records contain kind, v1, v2, and line. Run rows contain id, arm,
    rep, out, ms, prompt, generated, and optionally rss_bytes. Quality and
    paired comparisons use repetition 1. The safety gate scans all three
    repetitions. Missing or invalid output counts as error. `validated`
    reuses `4B` output and its times refer to the supplied record.
    """
    if split not in ('H', 'G', 'D'):
        raise ValueError('invalid split')
    ids, selected = select_rows(rows, key, split)
    for case_id in ids:
        target = key[case_id]
        if (target['kind'] not in ('A', 'C') or target['v1'] not in ('U', 'N', 'R')
                or target['v2'] not in ('U', 'N', 'R')
                or type(target['line']) is not int or not 1 <= target['line'] <= 3):
            raise ValueError(f'invalid label {case_id}')
    arms, scores, received = {}, {}, {}
    for arm in ARMS:
        arms[arm], scores[arm], received[arm] = score_arm(ids, key, selected, arm)
    for case_id in ids:
        for rep in (1, 2, 3):
            validated = selected.get((case_id, 'validated', rep), {}).get('out')
            original = selected.get((case_id, '4B', rep), {}).get('out')
            if validated is not None and (validated != original or decode(validated)[0] is None):
                raise ValueError(f'validator changed rather than abstained on case {case_id} rep {rep}')
    comparisons = [*combinations(('2B', '4B', '9B'), 2), ('generic', 'structured'),
                   ('structured', '4B'), ('4B', 'validated')]
    pairs = {}
    for left, right in comparisons:
        metrics = {}
        for field in FIELDS:
            first, second = scores[left][field], scores[right][field]
            metrics[field] = dict(paired(first, second),
                                  gain_ids=[i for i, a, b in zip(ids, first, second) if b and not a],
                                  loss_ids=[i for i, a, b in zip(ids, first, second) if a and not b])
        pairs[f'{left}->{right}'] = metrics
    policy = measure_policy(ids, key, received)
    transition_ids = []
    changed = [case_id for case_id in ids if key[case_id]['v1'] != key[case_id]['v2']]
    for rep in (1, 2, 3):
        ids_transitioned = [i for i in changed if decode(selected.get((i, '4B', rep), {}).get('out'))[1]
                            == key[i]['v1'] and decode(selected.get((i, 'v2', rep), {}).get('out'))[1]
                            == key[i]['v2']]
        transition_ids.append(ids_transitioned)
    policy['transition_observed_by_rep'] = transition_ids
    policy['first_update_observed_rep'] = next((i for i, ids_ in enumerate(transition_ids, 1)
                                               if ids_), None)
    return {'split': split, 'n': len(ids), 'primary_rep': 1, 'expected_reps': 3,
            'inference_new_charges_brl': 0, 'electricity_measured': False,
            'uncertainty': 'Conservative simultaneous Clopper–Pearson bounds per pair and field, '
                           'illustrative for the intentionally constructed synthetic cases.',
            'arms': arms, 'pairs': pairs, 'policy': policy}

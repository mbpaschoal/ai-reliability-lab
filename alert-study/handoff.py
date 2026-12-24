"""Local synthetic handoff with an unconditional veto on automatic action."""
from copy import deepcopy
import hashlib
import json
import math
import re
import time

from alerts import evaluate
from resolve import catalog, link


_GATE_NAMES = ('quality', 'critical_errors', 'stability')
_RESULT_KEYS = {
    'version', 'before', 'after', 'alert', 'why', 'issues',
    'raw', 'review', 'automatic', 'status',
}
_ALERT_PRIORITY = {
    'due': 'U',
    'conflict': 'R',
    'uncertain': 'R',
    'only_discarded': 'R',
    'later': None,
    'no_supported_alert': None,
}
_TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}')


def _digest(value):
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=True,
                         separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(encoded.encode('ascii')).hexdigest()


def _check_case(case):
    if (type(case) is not dict or set(case) != {'id', 'lines', 'selection'}
            or type(case['id']) is not str or not _TOKEN.fullmatch(case['id'])):
        raise ValueError('invalid synthetic case')
    selection = case['selection']
    if (type(selection) is not dict or type(selection.get('roles')) is not list
            or any(type(role) is not dict for role in selection['roles'])):
        raise ValueError('invalid synthetic selection')
    try:
        index = catalog(case['lines'])
        link(case['lines'], index, selection)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError) as exc:
        raise ValueError('invalid synthetic case evidence') from exc


def _receipt(case, result):
    selection = case['selection']
    if (type(result) is not dict or set(result) != _RESULT_KEYS
            or result['review'] is not True or result['automatic'] is not False
            or result['status'] != 'pending_analyst'
            or result['version'] != selection['version']
            or type(result['issues']) is not list
            or any(type(issue) is not str for issue in result['issues'])):
        raise ValueError('invalid alert result')
    kind = selection['kind'][0].upper()
    for code in (result['before'], result['after'], result['raw']):
        if code is not None and (type(code) is not str or not re.fullmatch(f'{kind}[URN][123]', code)):
            raise ValueError('invalid proposal')
    reason = result['why']
    alert = result['alert']
    if type(reason) is not str or reason not in _ALERT_PRIORITY:
        raise ValueError('invalid alert reason')
    priority = _ALERT_PRIORITY[reason]
    if priority is None:
        if alert is not None:
            raise ValueError('unexpected alert')
    elif type(alert) is not str or not re.fullmatch(f'{priority}[123]', alert):
        raise ValueError('invalid alert pointer')

    proposal = result['after']
    if (result['before'] != (None if result['issues'] else result['raw'])
            or (proposal is not None and (
                proposal != result['before']
                or not (proposal[1:] == alert or (priority is None and proposal[1] == 'N'))
            ))):
        raise ValueError('inconsistent proposal')
    warning = None if alert is None else {
        'priority': priority, 'evidence_id': int(alert[1]),
    }
    return {
        'document': result['version'],
        'selection': _digest(selection),
        'request_id': selection['request'],
        'proposal': proposal,
        'alert': warning,
        'why': reason,
        'issues': result['issues'].copy(),
        'review': True,
        'automatic': False,
        'status': 'pending_analyst',
    }


class Handoff:
    """Ordered batch of synthetic cases. All decisions remain in the simulator.

    The caller may save and restore a checkpoint between runs. It binds the
    accepted prefix to the profile, cases, and selections. It is not signed.
    Each restored receipt is verified against the current deterministic evaluator.
    """

    def __init__(self, profile, cases, gates, *, checkpoint=None):
        if type(profile) is not str or not _TOKEN.fullmatch(profile):
            raise ValueError('invalid synthetic profile')
        if type(cases) is not list or not cases or type(gates) is not dict:
            raise ValueError('invalid synthetic batch')
        if set(gates).difference(_GATE_NAMES):
            raise ValueError('invalid synthetic gate')
        self._cases = deepcopy(cases)
        for case in self._cases:
            _check_case(case)
        if len({case['id'] for case in self._cases}) != len(self._cases):
            raise ValueError('duplicate synthetic case')
        self._binding = _digest({'profile': profile, 'cases': self._cases})
        self._gates = {
            name: gates.get(name) if type(gates.get(name)) is bool else None
            for name in _GATE_NAMES
        }
        self._results = {}
        self._startup = 'unknown'
        self._execution = 'idle'
        self._decision = None
        if checkpoint is not None:
            self._restore(checkpoint)

    def _restore(self, checkpoint):
        if type(checkpoint) is not dict or set(checkpoint) != {'version', 'binding', 'prefix', 'digest'}:
            raise ValueError('invalid checkpoint')
        body = {key: checkpoint[key] for key in ('version', 'binding', 'prefix')}
        prefix = body['prefix']
        try:
            if (type(body['version']) is not int or body['version'] != 1
                    or body['binding'] != self._binding
                    or type(prefix) is not list or len(prefix) > len(self._cases)
                    or checkpoint['digest'] != _digest(body)):
                raise ValueError('invalid checkpoint')
            for case, saved in zip(self._cases, prefix):
                receipt = _receipt(case, evaluate(case['lines'], case['selection']))
                if _digest(saved) != _digest({'id': case['id'], 'receipt': receipt}):
                    raise ValueError('invalid checkpoint receipt')
                self._results[case['id']] = receipt
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError('invalid checkpoint') from exc

    def checkpoint(self):
        body = {
            'version': 1,
            'binding': self._binding,
            'prefix': [{'id': key, 'receipt': value} for key, value in self._results.items()],
        }
        return deepcopy({**body, 'digest': _digest(body)})

    def _expand_allowed(self):
        return (self._startup == 'ready' and self._execution == 'complete'
                and all(value is True for value in self._gates.values()))

    def status(self):
        return {
            'startup': self._startup,
            'execution': self._execution,
            'gates': self._gates.copy(),
            'expand_allowed': self._expand_allowed(),
            'decision': self._decision,
            'automatic': False,
            'results': deepcopy(self._results),
        }

    def decide(self, role, decision):
        if role != 'approver' or decision not in ('manual', 'correct', 'expand'):
            raise ValueError('invalid simulated decision')
        if decision == 'expand' and not self._expand_allowed():
            raise ValueError('expansion blocked')
        self._decision = decision
        return self.status()

    def run(self, evaluator=evaluate, *, startup_ok=True, timeout_seconds=None, stop_after=None):
        """Process the pending prefix in order, checking the budget between calls.

        A running evaluator is synchronous. It may raise TimeoutError itself.
        A result arriving after the deadline is discarded, even if valid.
        """
        if timeout_seconds is not None:
            try:
                if type(timeout_seconds) not in (int, float) or timeout_seconds < 0:
                    raise ValueError('invalid timeout')
                timeout_seconds = float(timeout_seconds)
            except OverflowError as exc:
                raise ValueError('invalid timeout') from exc
            if not math.isfinite(timeout_seconds):
                raise ValueError('invalid timeout')
        if stop_after is not None and (type(stop_after) is not int or stop_after < 0):
            raise ValueError('invalid interruption point')
        if startup_ok is not True:
            self._startup = 'startup_failed'
            self._execution = 'idle'
            self._decision = None
            return self.status()

        self._startup = 'ready'
        deadline = None if timeout_seconds is None else time.monotonic() + timeout_seconds
        for processed, case in enumerate(self._cases[len(self._results):]):
            if deadline is not None and time.monotonic() >= deadline:
                self._execution = 'timed_out'
                break
            if processed == stop_after:
                self._execution = 'interrupted'
                break
            try:
                result = evaluator(deepcopy(case['lines']), deepcopy(case['selection']))
                receipt = _receipt(case, result)
                if evaluator is not evaluate:
                    expected = evaluate(case['lines'], case['selection'])
                    if _digest(result) != _digest(expected):
                        raise ValueError('result does not match source evaluation')
            except TimeoutError:
                self._execution = 'timed_out'
                break
            except Exception:
                # Do not retain a document, callback output or exception text.
                self._execution = 'invalid_output'
                break
            if deadline is not None and time.monotonic() >= deadline:
                self._execution = 'timed_out'
                break
            self._results[case['id']] = receipt
        else:
            self._execution = 'complete'
        if self._execution != 'complete':
            self._decision = None
        return self.status()

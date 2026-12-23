"""Conservative evidence gate for the synthetic Portuguese v1 benchmark."""

import re
import unicodedata
from datetime import date, timedelta


BASE_DATE = date(2026, 6, 10)
CLAUSE = re.compile(
    r"[;.!?]+|,?\s+\b(?:mas|porem|contudo)\b\s+"
    r"|,\s+(?=(?:novo prazo|nova data|prazo|vencimento)\b)"
)
REQUEST = re.compile(
    r"\b(?:pedid[oa]|solicit\w*|requer\w*|precis\w*|queremos)\s+"
    r"(?:atual\s+)?(?:(?:de|a|o|uma|um)\s+)*(acesso|copia)\b"
)
HISTORICAL = re.compile(r"\b(?:antig[oa]|anterior|original|historico)\b")
NEGATED = re.compile(
    r"\b(?:negad[oa]|cancelad[oa]|descartad[oa]|revogad[oa]|invalidad[oa])\b"
    r"|\bnao\s+(?:e|era|foi|houve|vale|vence|sera|se aplica)\b"
)
DEADLINE = re.compile(r"\b(?:prazo|venc\w*|entreg\w*|prorrog\w*)\b")
CORRECTION = re.compile(
    r"\b(?:corrigid[oa]|retificad[oa]|prorrogad[oa]|substituid[oa])\b"
    r"|\b(?:novo prazo|nova data)(?:\s+confirmad[oa])?\b"
)
UNCERTAIN = re.compile(
    r"\b(?:ausente|indefinid[oa]|ambigu[oa]|incert[oa]|indisponivel|pendente|talvez|"
    r"provavel|estimad[oa]|possivel)\b"
    r"|\b(?:em branco|a confirmar|sem (?:prazo|data|preenchimento|confirmacao)|"
    r"nao (?:informad[oa]|disponivel|confirmad[oa]))\b"
    r"|\b(?:solicit\w*|pedid[oa]|propost[oa])\s+(?:de\s+)?prorrog\w*\b"
    r"|\b(?:prorrogacao (?:solicitada|proposta)|se prorrogad[oa])\b"
)
ROUTINE = re.compile(r"\b(?:na rotina|de rotina|fluxo rotineiro|atendimento rotineiro)\b")
ABSOLUTE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b|\b(\d{4})-(\d{2})-(\d{2})\b")
RELATIVE = {"anteontem": -2, "ontem": -1, "hoje": 0, "amanha": 1}
COUNTS = dict(zip(("um", "dois", "tres", "quatro", "cinco", "seis", "sete"), range(1, 8)))
WEEKDAYS = ("segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo")


def _normalize(line):
    return "".join(
        char for char in unicodedata.normalize("NFKD", line.casefold())
        if not unicodedata.combining(char)
    )


def _dates(clause):
    dates = set()
    for day, month, year, iso_year, iso_month, iso_day in ABSOLUTE.findall(clause):
        dates.add(date(int(year or iso_year), int(month or iso_month), int(day or iso_day)))
    for word, offset in RELATIVE.items():
        if re.search(rf"\b{word}\b", clause):
            dates.add(BASE_DATE + timedelta(days=offset))
    relative_count = re.search(r"\bdaqui\s+a\s+(\w+)\s+dias?\b", clause)
    if relative_count:
        token = relative_count[1]
        offset = int(token) if token.isdecimal() else COUNTS[token]
        dates.add(BASE_DATE + timedelta(days=offset))
    for weekday, name in enumerate(WEEKDAYS):
        if re.search(rf"\bnest[ae]\s+{name}(?:-feira)?\b", clause):
            dates.add(BASE_DATE + timedelta(days=weekday - BASE_DATE.weekday()))
    return dates


def _deadline_evidence(clause):
    """Return an optional deadline date, optional time, and priority."""
    routine = bool(ROUTINE.search(clause)) and not re.search(r"\b(?:fora|exceto|nao segue)\b", clause)
    if not (DEADLINE.search(clause) or CORRECTION.search(clause) or routine):
        return None
    if HISTORICAL.search(clause) and not CORRECTION.search(clause):
        return None
    if UNCERTAIN.search(clause):
        return None, None, "R"
    if NEGATED.search(clause):
        return None, None, None
    try:
        dates = _dates(clause)
    except (ValueError, OverflowError, KeyError):
        return None, None, "R"
    if len(dates) > 1 or (not dates and not routine):
        return None, None, "R"
    if not dates:
        return None, None, "N"
    deadline = dates.pop()
    times = re.findall(r"\bas\s+(\d{1,2})(?:h(\d{2})?|:(\d{2}))\b", clause)
    hours = {(int(hour), int(minutes or colon_minutes or 0)) for hour, minutes, colon_minutes in times}
    if len(hours) > 1 or any(hour > 23 or minute > 59 for hour, minute in hours):
        return None, None, "R"
    priority = "U" if deadline <= BASE_DATE else "N"
    if routine and priority == "U":
        return None, None, "R"
    return deadline, next(iter(hours), None), priority


def check(lines, code):
    """Accept supported v1 codes. False requests abstention without suggesting a code."""
    if not isinstance(code, str) or not re.fullmatch(r"[AC][UNR][123]", code):
        return False
    if not isinstance(lines, (list, tuple)) or len(lines) != 3:
        return False
    if any(not isinstance(line, str) or len(line) > 2000 for line in lines):
        return False

    request_types = set()
    evidence = []
    negated = None
    missing = None
    conflict = None
    for source, line in enumerate(lines, 1):
        for clause in CLAUSE.split(_normalize(line)):
            for match in REQUEST.finditer(clause):
                prefix = clause[:match.start(1)]
                suffix = clause[match.end(1):]
                withdrawn = re.match(r"^\s+(?:(?:foi|esta)\s+)?(?:cancelad[oa]|revogad[oa]|invalidad[oa])\b", suffix)
                if not withdrawn and not HISTORICAL.search(prefix) and not NEGATED.search(prefix):
                    request_types.add({"acesso": "A", "copia": "C"}[match[1]])
            item = _deadline_evidence(clause)
            if item is None:
                continue
            deadline, time, priority = item
            if priority is None:
                negated = source
                continue
            if CORRECTION.search(clause) and priority != "R":
                evidence.clear()
                missing = conflict = None
            if priority == "R":
                missing = source
                continue
            for prior_date, prior_time, prior_priority, _ in evidence:
                incompatible_date = deadline and prior_date and deadline != prior_date
                incompatible_time = time and prior_time and time != prior_time
                if priority != prior_priority or incompatible_date or incompatible_time:
                    conflict = conflict or source
            evidence.append((deadline, time, priority, source))

    request_type, priority, source_digit = code
    source = int(source_digit)
    if request_types != {request_type}:
        return False
    if conflict is not None or missing is not None:
        return priority == "R" and source == (conflict or missing)
    if not evidence and negated is not None:
        return priority == "R" and source == negated
    return any((priority, source) == item[2:] for item in evidence)

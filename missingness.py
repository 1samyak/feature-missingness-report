"""Missingness-only diagnostics for row dictionaries."""
from collections import Counter
from collections.abc import Mapping
from math import isnan


def _missing_reason(row, feature, blank, nan):
    if feature not in row:
        return "absent"
    value = row[feature]
    if value is None:
        return "null"
    if blank and isinstance(value, str) and not value.strip():
        return "blank"
    if nan and isinstance(value, float) and isnan(value):
        return "nan"
    return None


def report(rows, features, *, blank_is_missing=True, nan_is_missing=True):
    """Return counts, rates, and patterns; no present field values are returned."""
    features = list(features)
    if not features or any(not isinstance(f, str) or not f for f in features):
        raise ValueError("features must contain nonempty string names")
    if len(set(features)) != len(features):
        raise ValueError("features must be unique")
    counts = {f: Counter() for f in features}
    patterns = Counter()
    n = complete = 0
    for row in rows:
        if not isinstance(row, Mapping):
            raise TypeError("each row must be a mapping")
        n += 1
        pattern = []
        for f in features:
            reason = _missing_reason(row, f, blank_is_missing, nan_is_missing)
            if reason is not None:
                counts[f][reason] += 1
                pattern.append(f)
        patterns[tuple(pattern)] += 1
        complete += not pattern
    summaries = {}
    for f, categories in counts.items():
        missing = sum(categories.values())
        summaries[f] = {
            "missing": missing,
            "rate": missing / n if n else None,
            "absent": categories["absent"],
            "null": categories["null"],
            "blank": categories["blank"],
            "nan": categories["nan"],
        }
    return {
        "rows": n,
        "complete_rows": complete,
        "features": summaries,
        "patterns": [
            {"missing_features": list(pattern), "rows": count}
            for pattern, count in sorted(patterns.items(), key=lambda item: (-item[1], item[0]))
        ],
    }

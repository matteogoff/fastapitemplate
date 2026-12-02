"""Parse the collection query parameters (`q`, `sort_by`, `fields`) defined in api.yaml."""
import json
import re
from datetime import datetime, timezone
from typing import Any, Collection, List, Optional, Set, Tuple


class QueryParseError(ValueError):
    """A query parameter could not be parsed. Reported to the client as 400."""


# Only plain comparison/logical operators are accepted. Anything that can run
# server-side code ($where, $function, $accumulator, $expr, ...) is rejected.
ALLOWED_OPERATORS = frozenset({
    "$eq", "$ne", "$gt", "$gte", "$lt", "$lte", "$in", "$nin",
    "$and", "$or", "$nor", "$not",
    "$regex", "$options", "$all", "$exists", "$elemMatch", "$size",
})

_DATE_PATTERN = re.compile(r"^Date\('(?P<value>[^']+)'\)$")


def parse_search_query(q: Optional[str]) -> dict:
    """Parse `q`, a JSON object in MongoDB query syntax, into a filter document.

    String values of the form "Date('<ISO-8601>')" become datetimes; dates
    without a timezone are treated as UTC.
    """
    if not q:
        return {}
    try:
        parsed = json.loads(q)
    except json.JSONDecodeError as exc:
        raise QueryParseError(f"q is not valid JSON: {exc.msg}") from exc
    if not isinstance(parsed, dict):
        raise QueryParseError("q must be a JSON object")
    return _convert(parsed)


def _convert(value: Any) -> Any:
    if isinstance(value, dict):
        converted = {}
        for key, item in value.items():
            if key.startswith("$"):
                if key not in ALLOWED_OPERATORS:
                    raise QueryParseError(f"Query operator '{key}' is not allowed")
            elif key.split(".")[0] == "_id":
                raise QueryParseError("Querying on '_id' is not allowed")
            converted[key] = _convert(item)
        return converted
    if isinstance(value, list):
        return [_convert(item) for item in value]
    if isinstance(value, str):
        match = _DATE_PATTERN.match(value)
        if match:
            return _parse_date(match.group("value"))
    return value


def _parse_date(text: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise QueryParseError(f"Invalid ISO-8601 date: '{text}'") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def _split(value: Optional[str]) -> List[str]:
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def parse_sort(sort_by: Optional[str], allowed_fields: Collection[str]) -> List[Tuple[str, int]]:
    """Parse `sort_by=+field1,-field2` into [("field1", 1), ("field2", -1)]."""
    result = []
    for item in _split(sort_by):
        direction, name = item[0], item[1:]
        if direction not in "+-":
            raise QueryParseError(f"sort_by entry '{item}' must start with '+' or '-'")
        if name not in allowed_fields:
            raise QueryParseError(f"Cannot sort by unknown field '{name}'")
        result.append((name, 1 if direction == "+" else -1))
    return result


def parse_fields(fields: Optional[str], allowed_fields: Collection[str]) -> Optional[Set[str]]:
    """Parse `fields=field1,field2`. Returns None when every field should be returned."""
    names = _split(fields)
    if not names:
        return None
    unknown = sorted(set(names) - set(allowed_fields))
    if unknown:
        raise QueryParseError(f"Unknown field(s): {', '.join(unknown)}")
    return set(names)

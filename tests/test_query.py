from datetime import datetime, timezone

import pytest

from src.api.query import QueryParseError, parse_fields, parse_search_query, parse_sort

FIELDS = {"fqdn", "vCPUs", "type"}


class TestParseSearchQuery:
    @pytest.mark.parametrize("q", [None, ""])
    def test_empty_query_matches_everything(self, q):
        assert parse_search_query(q) == {}

    def test_parses_operators(self):
        q = '{"vCPUs": {"$gte": 4}, "$or": [{"fqdn": {"$regex": "^web"}}, {"type": "PhysicalServer"}]}'

        assert parse_search_query(q) == {
            "vCPUs": {"$gte": 4},
            "$or": [{"fqdn": {"$regex": "^web"}}, {"type": "PhysicalServer"}],
        }

    def test_converts_dates_and_assumes_utc(self):
        result = parse_search_query('{"build_date": {"$gte": "Date(\'2020-01-01\')"}}')

        assert result == {"build_date": {"$gte": datetime(2020, 1, 1, tzinfo=timezone.utc)}}

    def test_keeps_explicit_timezone(self):
        result = parse_search_query('{"d": "Date(\'2020-01-01T10:00:00+02:00\')"}')

        assert result["d"].utcoffset().total_seconds() == 7200

    @pytest.mark.parametrize("q, message", [
        ("{bad", "not valid JSON"),
        ("[1, 2]", "must be a JSON object"),
        ('{"$where": "true"}', "'$where' is not allowed"),
        ('{"a": {"$function": {}}}', "'$function' is not allowed"),
        ('{"$and": [{"$expr": {}}]}', "'$expr' is not allowed"),
        ('{"_id": "abc"}', "'_id' is not allowed"),
        ('{"_id.x": 1}', "'_id' is not allowed"),
        ('{"d": "Date(\'yesterday\')"}', "Invalid ISO-8601 date"),
    ])
    def test_rejects_invalid_queries(self, q, message):
        with pytest.raises(QueryParseError, match=message.replace("$", r"\$")):
            parse_search_query(q)


class TestParseSort:
    def test_parses_directions_in_order(self):
        assert parse_sort("+fqdn, -vCPUs", FIELDS) == [("fqdn", 1), ("vCPUs", -1)]

    @pytest.mark.parametrize("sort_by", [None, "", " , "])
    def test_empty_sort(self, sort_by):
        assert parse_sort(sort_by, FIELDS) == []

    def test_requires_direction(self):
        with pytest.raises(QueryParseError, match="must start with"):
            parse_sort("fqdn", FIELDS)

    def test_rejects_unknown_field(self):
        with pytest.raises(QueryParseError, match="unknown field 'secret'"):
            parse_sort("+secret", FIELDS)


class TestParseFields:
    def test_none_means_all_fields(self):
        assert parse_fields(None, FIELDS) is None
        assert parse_fields("", FIELDS) is None

    def test_parses_field_list(self):
        assert parse_fields("fqdn, type", FIELDS) == {"fqdn", "type"}

    def test_rejects_unknown_fields(self):
        with pytest.raises(QueryParseError, match="Unknown field\\(s\\): a, b"):
            parse_fields("fqdn,b,a", FIELDS)

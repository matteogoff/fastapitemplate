import asyncio
import json

from src.api.factories.serverFactory import get_server_repository
from src.main import app
from src.services import InvalidQueryError
from tests.helpers import insert, virtual


def fqdns(response):
    return [server["fqdn"] for server in response.json()]


def assert_error(response, status):
    assert response.status_code == status
    body = response.json()
    assert set(body) == {"detail", "status", "title", "type"}
    assert body["status"] == status
    return body


def test_returns_physical_and_virtual_servers(client):
    response = client.get("/servers")

    assert response.status_code == 200
    servers = {server["fqdn"]: server for server in response.json()}
    assert set(servers) == {"a-physical.test", "b-virtual.test", "c-virtual.test"}

    physical = servers["a-physical.test"]
    assert physical["type"] == "PhysicalServer"
    assert physical["hardware"] == "Dell R740"
    assert "vCPUs" not in physical

    virtual_server = servers["c-virtual.test"]
    assert virtual_server["type"] == "VirtualServer"
    assert virtual_server["vCPUs"] == 8
    assert virtual_server["pci"] is True
    assert isinstance(virtual_server["id"], str) and virtual_server["id"]


def test_filters_with_mongo_query(client):
    response = client.get("/servers", params={"q": json.dumps({"vCPUs": {"$gte": 8}})})

    assert response.status_code == 200
    assert fqdns(response) == ["c-virtual.test"]


def test_filters_with_logical_operators(client):
    query = {"$or": [{"fgid": "00007"}, {"type": "PhysicalServer"}]}
    response = client.get("/servers", params={"q": json.dumps(query), "sort_by": "+fqdn"})

    assert fqdns(response) == ["a-physical.test", "c-virtual.test"]


def test_sorts_ascending_and_descending(client):
    ascending = client.get("/servers", params={"sort_by": "+fqdn"})
    descending = client.get("/servers", params={"sort_by": "-fqdn"})

    assert fqdns(ascending) == ["a-physical.test", "b-virtual.test", "c-virtual.test"]
    assert fqdns(descending) == list(reversed(fqdns(ascending)))


def test_sorts_by_multiple_fields(client):
    response = client.get("/servers", params={"sort_by": "+fgid,-fqdn"})

    assert fqdns(response) == ["b-virtual.test", "a-physical.test", "c-virtual.test"]


def test_pages_with_offset_and_limit(client):
    response = client.get("/servers", params={"sort_by": "+fqdn", "offset": 1, "limit": 1})

    assert fqdns(response) == ["b-virtual.test"]


def test_returns_only_requested_fields(client):
    response = client.get("/servers", params={"fields": "fqdn,type", "sort_by": "+fqdn"})

    assert response.status_code == 200
    assert response.json() == [
        {"fqdn": "a-physical.test", "type": "PhysicalServer"},
        {"fqdn": "b-virtual.test", "type": "VirtualServer"},
        {"fqdn": "c-virtual.test", "type": "VirtualServer"},
    ]


def test_skips_records_that_do_not_match_their_type(client, seeded_engine):
    broken = virtual("broken.test")
    broken.vCPUs = None
    asyncio.run(insert(seeded_engine, [broken]))

    response = client.get("/servers")

    assert response.status_code == 200
    assert "broken.test" not in fqdns(response)


def test_invalid_json_query_returns_400(client):
    body = assert_error(client.get("/servers", params={"q": "{not json"}), 400)
    assert body["title"] == "Bad Request"
    assert "not valid JSON" in body["detail"]


def test_disallowed_operator_returns_400(client):
    query = json.dumps({"$where": "sleep(1000)"})
    body = assert_error(client.get("/servers", params={"q": query}), 400)
    assert "$where" in body["detail"]


def test_sort_without_direction_returns_400(client):
    assert_error(client.get("/servers", params={"sort_by": "fqdn"}), 400)


def test_unknown_field_returns_400(client):
    assert_error(client.get("/servers", params={"fields": "fqdn,password"}), 400)


def test_limit_out_of_range_returns_400(client):
    body = assert_error(client.get("/servers", params={"limit": 0}), 400)
    assert "limit" in body["detail"]


def test_query_rejected_by_database_returns_400(client):
    class RejectingRepository:
        async def query_servers(self, **kwargs):
            raise InvalidQueryError("bad $regex")

    app.dependency_overrides[get_server_repository] = RejectingRepository

    body = assert_error(client.get("/servers"), 400)
    assert body["detail"] == "bad $regex"


def test_post_is_not_allowed(client):
    assert_error(client.post("/servers"), 405)


def test_unknown_route_returns_error_model(client):
    assert_error(client.get("/does-not-exist"), 404)

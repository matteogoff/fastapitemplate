import pytest

from src.services.repositories.servers import ServerRepository
from tests.helpers import insert, physical, virtual


@pytest.fixture
async def repository(engine):
    await insert(engine, [
        virtual("b.test", vCPUs=2),
        virtual("c.test", vCPUs=16),
        physical("a.test"),
    ])
    return ServerRepository(engine)


async def test_returns_all_records_in_insertion_order_by_default(repository):
    records = await repository.query_servers()

    assert [r.fqdn for r in records] == ["b.test", "c.test", "a.test"]


async def test_applies_filter(repository):
    records = await repository.query_servers(query={"type": "PhysicalServer"})

    assert [r.fqdn for r in records] == ["a.test"]
    assert records[0].hardware == "Generic 2U"


async def test_applies_sort_skip_and_limit(repository):
    records = await repository.query_servers(sort=[("fqdn", -1)], skip=1, limit=1)

    assert [r.fqdn for r in records] == ["b.test"]


async def test_returns_empty_list_when_nothing_matches(repository):
    assert await repository.query_servers(query={"fqdn": "missing.test"}) == []

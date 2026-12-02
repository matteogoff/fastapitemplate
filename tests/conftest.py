import asyncio

import pytest
from fastapi.testclient import TestClient
from mongomock_motor import AsyncMongoMockClient
from odmantic import AIOEngine

from src.api.factories.database import get_engine
from src.main import app
from tests.helpers import insert, physical, virtual


@pytest.fixture
def engine() -> AIOEngine:
    """An ODMantic engine backed by an in-memory MongoDB mock."""
    return AIOEngine(client=AsyncMongoMockClient(), database="test")


@pytest.fixture
def sample_servers():
    return [
        virtual("b-virtual.test", vCPUs=4),
        virtual("c-virtual.test", vCPUs=8, fgid="00007", pci=True),
        physical("a-physical.test", hardware="Dell R740"),
    ]


@pytest.fixture
def seeded_engine(engine, sample_servers) -> AIOEngine:
    asyncio.run(insert(engine, sample_servers))
    return engine


@pytest.fixture
def client(seeded_engine):
    """A TestClient whose requests use the seeded mock database."""
    app.dependency_overrides[get_engine] = lambda: seeded_engine
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

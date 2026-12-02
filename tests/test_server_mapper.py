from src.api.mappers.serverMapper import ServerMapper
from src.api.models.server_models import PhysicalServer, VirtualServer
from src.services.models.server_models import ServerRecord
from tests.helpers import physical, virtual

mapper = ServerMapper()


def test_maps_virtual_server():
    record = virtual("v.test", vCPUs=8, cost_accountable_fgid="00009", build_date="2024-01-02", pci=False)

    result = mapper.map_to_response(record)

    assert result == VirtualServer(
        id=str(record.id),
        fgid="00006",
        cost_accountable_fgid="00009",
        fqdn="v.test",
        vCPUs=8,
        build_date="2024-01-02",
        pci=False,
    )


def test_maps_physical_server():
    record = physical("p.test", hardware="HPE DL380")

    result = mapper.map_to_response(record)

    assert result == PhysicalServer(id=str(record.id), fgid="00006", fqdn="p.test", hardware="HPE DL380")


def test_skips_unknown_types():
    record = ServerRecord(type="Router", fgid="00006", fqdn="r.test")

    assert mapper.map_to_response(record) is None


def test_skips_records_missing_required_fields():
    record = ServerRecord(type="VirtualServer", fgid="00006", fqdn="v.test")  # no vCPUs

    assert mapper.map_to_response(record) is None


def test_map_list_drops_unmappable_records():
    records = [virtual("v.test"), ServerRecord(type="Router", fgid="1", fqdn="r.test"), physical("p.test")]

    assert [server.fqdn for server in mapper.map_list_to_response(records)] == ["v.test", "p.test"]


def test_storage_field_translates_id():
    assert mapper.storage_field("id") == "_id"
    assert mapper.storage_field("fqdn") == "fqdn"

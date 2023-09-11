from typing import List, Union
from src.services.models.server_models import *
from src.api.models.server_models import *

class ServerMapper():

    def map_list_to_response(self, input:List[Union[VirtualServerRecord, PhysicalServerRecord]]) -> List[Union[VirtualServer, PhysicalServer]]:
        results:List[Union[VirtualServer, PhysicalServer]] = []
        
        for item in input:
            if type(item) == VirtualServerRecord:
                results.append(VirtualServer(
                    type = item.type,
                    fgid = item.fgid,
                    cost_accountable_fgid=item.cost_accountable_fgid,
                    fqdn=item.fqdn,
                    vCPUs=item.vCPUs,
                    build_date=item.build_date,
                    pci = item.pci
                ))
            elif type(item) == PhysicalServerRecord:
                results.append(PhysicalServer(
                    type = item.type,
                    fgid = item.fgid,
                    cost_accountable_fgid=item.cost_accountable_fgid,
                    fqdn=item.fqdn,
                    hardware=item.hardware
                ))

        return results
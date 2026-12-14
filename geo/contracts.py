"""Version 5 bounded geo-plan request, no embedded authority or paths."""
from dataclasses import dataclass
import json
from bridge.contracts import LabError
from mutation.contracts import identifier,sha,canonical
from geo.plans import catalogue,scope


@dataclass(frozen=True)
class GeoRequest:
    approval_id:str
    fixture_id:str
    source_sha256:str
    geometry_revision:str
    plan_id:str
    parameters:dict
    scope:dict
    operation:str='geo_plan'
    tool_version:str='0.3.0'
    schema_version:int=5

    def checked(self):
        identifier(self.approval_id);sha(self.source_sha256);sha(self.geometry_revision)
        if (self.fixture_id!='geo001' or self.operation!='geo_plan' or self.tool_version!='0.3.0'
                or type(self.schema_version)is not int or self.schema_version!=5 or type(self.plan_id)is not str
                or self.plan_id not in catalogue() or type(self.parameters)is not dict or type(self.scope)is not dict):
            raise LabError('Unknown geo contract')
        if canonical(self.parameters)!=canonical(catalogue()[self.plan_id]) or canonical(self.scope)!=canonical(scope(self.plan_id)):
            raise LabError('Plan/creation/vertex/axis scope differs from reviewed synthetic specification')
        return self

    def data(self):
        self.checked();return json.loads(canonical(self.__dict__))


def parse_request(data):
    if type(data)is not dict or set(data)!=set(GeoRequest.__dataclass_fields__):raise LabError('Invalid geo request fields')
    try:return GeoRequest(**data).checked()
    except (TypeError,ValueError,KeyError) as exc:raise LabError('Invalid geo request') from exc

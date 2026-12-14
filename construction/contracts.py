"""Version 2 bounded construction-plan request, no embedded authority or paths."""
from dataclasses import dataclass
import copy
from bridge.contracts import LabError
from mutation.contracts import identifier,sha,canonical
from construction.plans import catalogue,scope


@dataclass(frozen=True)
class ConstructionRequest:
    approval_id:str
    fixture_id:str
    source_sha256:str
    geometry_revision:str
    plan_id:str
    parameters:dict
    scope:dict
    operation:str='construction_plan'
    tool_version:str='0.2.0'
    schema_version:int=2

    def checked(self):
        identifier(self.approval_id);sha(self.source_sha256);sha(self.geometry_revision)
        if (self.fixture_id!='construction001' or self.operation!='construction_plan' or self.tool_version!='0.2.0'
                or type(self.schema_version)is not int or self.schema_version!=2 or type(self.plan_id)is not str
                or self.plan_id not in catalogue() or type(self.parameters)is not dict or type(self.scope)is not dict):
            raise LabError('Unknown construction contract')
        if canonical(self.parameters)!=canonical(catalogue()[self.plan_id]) or canonical(self.scope)!=canonical(scope(self.plan_id)):
            raise LabError('Plan/creation/vertex/axis scope differs from reviewed synthetic specification')
        return self

    def data(self):
        self.checked();return copy.deepcopy(self.__dict__)


def parse_request(data):
    if type(data)is not dict or set(data)!=set(ConstructionRequest.__dataclass_fields__):raise LabError('Invalid construction request fields')
    try:return ConstructionRequest(**data).checked()
    except (TypeError,ValueError,KeyError) as exc:raise LabError('Invalid construction request') from exc

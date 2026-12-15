"""Version 6 bounded geo-plan request, no embedded authority or paths."""
from dataclasses import dataclass
import json
from bridge.contracts import LabError
from mutation.contracts import identifier,sha,canonical
from references.intake import verify_admission
from references.plans import CASES,scope,plan


@dataclass(frozen=True)
class ReferenceRequest:
    approval_id:str
    fixture_id:str
    source_sha256:str
    geometry_revision:str
    plan_id:str
    parameters:dict
    scope:dict
    admission:dict
    receipt_sha256:str
    operation:str='reference_plan'
    tool_version:str='0.3.1'
    schema_version:int=6

    def checked(self):
        identifier(self.approval_id);sha(self.source_sha256);sha(self.geometry_revision)
        if (self.fixture_id!='geo001' or self.operation!='reference_plan' or self.tool_version!='0.3.1'
                or type(self.schema_version)is not int or self.schema_version!=6 or type(self.plan_id)is not str
                or self.plan_id not in CASES or type(self.parameters)is not dict or type(self.scope)is not dict):
            raise LabError('Unknown geo contract')
        digest=verify_admission(CASES[self.plan_id],self.admission,sha(self.receipt_sha256))
        if self.parameters.get('admission_sha256')!=digest:
            raise LabError('Unbound receipt')
        if canonical(self.parameters)!=canonical(plan(self.plan_id)) or canonical(self.scope)!=canonical(scope(self.plan_id)):
            raise LabError('Plan/creation/vertex/axis scope differs from reviewed synthetic specification')
        return self

    def data(self):
        self.checked();return json.loads(canonical(self.__dict__))


def parse_request(data):
    if type(data)is not dict or set(data)!=set(ReferenceRequest.__dataclass_fields__):raise LabError('Invalid geo request fields')
    try:return ReferenceRequest(**data).checked()
    except (TypeError,ValueError,KeyError) as exc:raise LabError('Invalid geo request') from exc

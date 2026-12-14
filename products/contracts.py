"""Version 4 bounded products-plan request, no embedded authority or paths."""
from dataclasses import dataclass
import copy
from bridge.contracts import LabError
from mutation.contracts import identifier,sha,canonical
from products.plans import catalogue,scope


@dataclass(frozen=True)
class ProductRequest:
    approval_id:str
    fixture_id:str
    source_sha256:str
    geometry_revision:str
    plan_id:str
    parameters:dict
    scope:dict
    operation:str='products_plan'
    tool_version:str='0.2.2'
    schema_version:int=4

    def checked(self):
        identifier(self.approval_id);sha(self.source_sha256);sha(self.geometry_revision)
        if (self.fixture_id!='products001' or self.operation!='products_plan' or self.tool_version!='0.2.2'
                or type(self.schema_version)is not int or self.schema_version!=4 or type(self.plan_id)is not str
                or self.plan_id not in catalogue() or type(self.parameters)is not dict or type(self.scope)is not dict):
            raise LabError('Unknown products contract')
        if canonical(self.parameters)!=canonical(catalogue()[self.plan_id]) or canonical(self.scope)!=canonical(scope(self.plan_id)):
            raise LabError('Plan/creation/vertex/axis scope differs from reviewed synthetic specification')
        return self

    def data(self):
        self.checked();return copy.deepcopy(self.__dict__)


def parse_request(data):
    if type(data)is not dict or set(data)!=set(ProductRequest.__dataclass_fields__):raise LabError('Invalid products request fields')
    try:return ProductRequest(**data).checked()
    except (TypeError,ValueError,KeyError) as exc:raise LabError('Invalid products request') from exc

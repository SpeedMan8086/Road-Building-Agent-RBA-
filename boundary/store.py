"""ENG-004 journal/locking/consumption with a distinct signed boundary schema."""
import time,secrets,uuid
from mutation.store import Store as MutationStore
from mutation.contracts import LIMITS
from bridge.contracts import LabError
from boundary.contracts import BoundaryRequest,parse_request
from boundary.plans import catalogue,scope


class Store(MutationStore):
    request_type=BoundaryRequest
    fixture_ids=('boundary001',)

    def issue(self,plan_id,operator,ttl=3600):
        if operator!='SYNTHETIC_ENGINEER_ENG006' or plan_id not in catalogue() or type(ttl)is not int or not 0<ttl<=3600:
            raise LabError('Trusted synthetic boundary issuer/plan required')
        with self.transaction() as db:
            f=self.get(db,'fixture','boundary001')
            req=BoundaryRequest(uuid.uuid4().hex,'boundary001',f['sha256'],f['revision'],plan_id,catalogue()[plan_id],scope(plan_id)).data()
            issued=self.clock(db)
            a={'request':req,'issuer':operator,'synthetic_only':True,'nonce':secrets.token_hex(16),'issued':issued,
               'expires':issued+ttl,'limits':LIMITS,'scope':req['scope'],'state':'issued','transaction':None}
            self.put(db,'approval',req['approval_id'],a);self.event(db,{'event':'approval_issued','approval':req['approval_id'],'plan':plan_id})
        return req

    def check(self,db,req,transaction=None):
        req=parse_request(req).data();a=self.get(db,'approval',req['approval_id']);f=self.get(db,'fixture',req['fixture_id'])
        if (a['request']!=req or a['synthetic_only'] is not True or a['issuer']!='SYNTHETIC_ENGINEER_ENG006'
                or not self.current(db,a) or a['limits']!=LIMITS or a['scope']!=req['scope']
                or f['sha256']!=req['source_sha256'] or f['revision']!=req['geometry_revision']
                or a['state']!=('consumed' if transaction else 'issued') or a['transaction']!=transaction):
            raise LabError('Boundary approval expired/revoked/replayed or scope/revision mismatch')
        return a

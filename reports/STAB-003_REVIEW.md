# Issue #14 • STAB-03 authorization journal

Engineering correction only. PM independent review required. See STAB-003_QUALIFICATION.json for exact revisions, changed implementation files and SHA-256 of raw logs. Only this report and its JSON supplement the tested code.

At oracle c23a96c run PYTHONPATH=src:. python -m unittest discover -s tests -p test_stab_records.py. All three failed on the original synthetic store. Each uses a fresh disposable database. No Blender or operational request was needed.

* 03a P0. After revocation an earlier valid approval record could be restored in isolation and claimed against an unchanged newer event log. Per-record authentication and the signed event count did not bind the two histories together.
* 03b P0. Deleting the live transaction record made unfinished work disappear even though the consumption event remained.
* 03c P1. Removing an already opened store's database caused SQLite to create an empty replacement before denial.

0ef21eb signs the ordered set of identities and record MACs into the event head including the initial empty state. It verifies before use and again on writes before commit, checks capacity before decoding, and opens the existing database in read-write mode without creation. All three denials passed. Historical journals lacking records_v2 fail closed. Keep them as evidence and use fresh isolated fixtures. Never re-sign old state, drop pending recoveries or reset a floor. PM must reconcile any pending historical transaction from separately trusted evidence before reuse. No in-place migration is authorized.

Linux Python 3.12.14 with installed setuptools 84.2.1, SOURCE_DATE_EPOCH=1700000000. Run python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir artifacts/stab . then python -m pip install --no-index --no-deps artifacts/stab/*.whl in a fresh venv. Run python scripts/check.py and rba --repository . from the repository root. All 147 passed. Thirteen active documents verified. See #14 for combined Blender qualification and final PR CI.

## Remaining P0 trust dependency

Full database replay together with an older valid head, same-user replacement of code or synthetic key and loss of a custodian remain outside the trust model. This private lab HMAC does not authenticate an executive. No production readiness claim.

CEO and platform security must first approve an isolated external witness and separate non-exportable test signer under distinct operator accounts. Require out-of-band key fingerprint and role enrollment, dual-reviewed rotation and revocation, trusted time with explicit expiry and denial on outage, separate read-only verification and restricted publication identities. Bind package, environment, transaction, head, prior head, monotonic counter and revocation epoch in an atomic compare-and-set receipt. Reserve before staging and finalize only after independent reread. On restart compare signed receipt and bytes before access. Deny lost witness, forks, stale clocks, revoked keys and incomplete publication. Recover via separately approved higher sequence only. Test backup rollback, key swap, witness loss, split publication, time failure and power loss at each durable boundary in a disposable isolated VM. Require PM evidence before any release decision. No service, key or OS change requested for this correction.

# STAB-001 â€¢ Integrated corrective review and Windows execution request

15 December 2026 JST â€¢ Draft on #21 â€¢ HOLD â€¢ [PM directive](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/issues/14#issuecomment-7730769573)

This supplements the [prior ledger](STAB-001_COMPLETION_REPORT.md), [#21 initial correction record](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/21) and [single owner packet](../docs/engineering/STAB-001_DECISIONS.md). Preserve all live pins, active doctrine, historical receipts and original branches. Initial integrated code through 133fad1793277244f3c0413c265e0be72768caa6 with the subsequent blocked recovery correction below. Final tested head, results and hashes follow in #21 to avoid self-reference. Compare against e0bed1f44d1bbbafc1e3b60d135e41a7756b84d5 for these changes and 04c98be74963094f7e7599cd1ed0f0bf177ece74 for the combined candidate.

## P1 engineering validation and qualification record

| First oracle | Observation | Corrective revision and limited result |
|---|---|---|
| 9f8e7efb5eca6056d54f6f678501f04981b52877 | 22 failures. Empty, partial and malformed measurements could satisfy checks over only the available entries. | 217ffc37951085aa00aefc726f748d231a7ce4a8 enforces road cardinality, numeric triples, areas and normals. Six focused tests passed. |
| dd4ba5d81657973913f5588c7894cc72cf599e5f | Nine failures. Counts and index bounds alone accepted duplicate, reversed, overlapping or unrelated triangles. Empty scene inventory and Boolean measurements could also pass. | 5c2ae6180b5da57e829810260810b2630c249681 checks directed boundary edges, pairing of internal edges and face membership in Blender face order. Both quad diagonals allowed. Requires the single synthetic scene, numeric scale and numeric areas. Focused 28 pass, one skip. Covers the approved simple fixtures, no general surface equivalence claim. |
| 230e8985021b36e68bd978c657b00db389dcdffb | Three invalid message types reached backend selection, one assertion failed and three subcases errored with a simulated unavailable provider. No signature acceptance or live bypass shown. | 133fad1793277244f3c0413c265e0be72768caa6 requires exact bytes before EVP selection in the isolated rehearsal. Windows three pass and one Linux-only skip. Rehearsal code digest changes to 34f7faed7638de4f186e9ef675236cb72489f19bd78236b0891fb76a53a684bd. Never reuse earlier rehearsal grants. |
| 00e0754225f757eeb66b64e9686582dd1e04388d | Absent decoded DEM5A qualification helper. Preparation gap. | 3c10674eda2e506fd74cdcdc89bcd11d794b87dc four synthetic tests passed. [Source basis and acceptance limits](../docs/engineering/JP-P01_PROVIDER.md). No real XML/schema, controls or data verified. |
| 5f46874a69aff4040c59f915ef8ea7085dc85c37 | Missing next-stage native profile. Preparation gap. | 5ea1f3b5fe3a138970aaa6388c9f34c7fd6803b9 five offline tests pass including simulated child evidence, real disposable signing store, checkpoint and byte recovery. No live keys. |

Red log SHA-256 in table order for the first three rows are 4c260c6ec1208f72e013b467196a176172ea2c31b77a3801e6109379889d378f, b3033193b9df85aa5610114fbf544070f236b0db8b681ee9a601857a74bb9078 and 66d2d88fc5b7e4a5f8a47ee25202793e23ee943c05024a9ff645868b2a55bfeb. Run python -B -m unittest tests.test_mutation.MutationValidationTests tests.test_bridge.BridgeTests tests.test_windows_inspection tests.test_dem5a_profile tests.test_crypto_preparation with repository and src on the import path. Full regression uses python -B scripts/check.py. All workstation temporaries stay within the approved lab.

[Run 49518285674](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49518285674) at b69413f3491d2504e0ff931c739fb4eb1ea9deb3 had 260 discovered, local 241 pass/19 skips, hosted Linux 256/4, hosted Windows 246/14. [Run 49519239113](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49519239113) at 5c2ae6180b5da57e829810260810b2630c249681 had 267 discovered, local 248/19, hosted Linux 263/4, hosted Windows 253/14. Zero failures. Latter log hashes in that order are fdf7f6959c20284ae88204b3e28e15fff7a50980d8c2f8eb3d625daf60d44f1c, 45567edb315104ee15ccb222adb9e460b90762da064bd7eba167c1b82dabf797 and 7466fb101513ab0dcb11f2e1c6947eb811efd7d60732c0a7ba287811f0f27a04. Hosted hashes use UTF-8 connector text.

## STAB-04/09-PM-05 and STAB-06 • trial 1 disposition and corrective submission

[PM review 6349472741](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/21#pullrequestreview-6349472741) approved one manual invocation on e8c1fde57a8e11187b0d34843fedf85308c3c005. That authorization is spent. No second run performed. Current code f0eb84d9f8cd4195f28fda250164a1538201f928 requires a new independent decision on the exact report head in #21. HOLD continues.

### Actual workstation evidence • QUARANTINED

Non-admin invocation below ran once. The preliminary raw Git comparison stopped on Windows CRLF in .gitattributes before any invocation. Git core.autocrlf and text=auto explained 53 conversions. All 385 tracked blobs matched with only the declared conversions normalized. No code, pinned document or script normalization needed. No untracked or ignored overlay. Pre/post checkout, 13 governing pins, original nominal project, receipt and 6,514 approved runtime hashes verified.

| Step | Observed result | SHA-256 |
|---|---|---|
| Factory offline probe | Actual Blender 5.3.1, exit 0, embedded Python 3.13.13, autoexec false | 759097662fa3d1098d10848f2bf1168e56f62e4d0d5b41e8ac0fef5dc65da356 |
| ENG-003 read | Exit 0. Exact expected read line, build banner and quit. Independent process identity matched report. | c9723b1a364a49d1d0fce4b4174a8cf76f2726800e6728557d1e968ee515191a |
| Reopened nominal copy | 94,456 bytes. Same digest as original. | cdc148357e9d05640a954559e85585d430e9a5877bffb7547903552bd09d079c |
| Inspection report | 22 vertices, 31 edges, 10 faces, 20 triangles, 22 boundary and nine interior edges, one component, zero loose elements. Maximum vertex error 3.8146972691777137e-7 m. | 7d82c7ffd9d14351de36bc7f9b70c0f7a53a6f1e42c268f87a61a440cb148273 |
| Read process record | Independently checked all four recorded artifacts, input, PID and oracle offline | c3aedeb60d8b839c1d87973bbe56ed9cae00ab4b2a079b3880843e2d22ef7539 |
| Supervisor | Exit 1 before second launch. Changed fixed tree. | 501509d82cf7a4c8f09f48270f0a69f69fa39f1a6cd3b1ae5d09b522fbe941fb |
| Private postcheck | Original 19 fixed inputs unchanged. Five additional bytecode files under fixed, 273 additional bytecode files in the isolated runtime. | a5b3b2b14723b9f8dd9ff1b0261773f18325226d94cdf875618eee3dc4d7afa7 |

The six remaining stages (limit, create_guard, source, corrupt, candidate, recovery) have no PIDs, logs or results. No journal, synthetic key or transaction was created. Retain the failed stage untouched. This was a successful measured read within a failed group. No protected-geometry refusal or project recovery credit.

### Corrective ledger • Windows engineering

- **P1 fixed-tree drift.** Child imports wrote CPython caches despite the process environment setting. Red ee51a5129609399ed1114e035ce0ee3691572328 reproduced cache generation for each of the four entry scripts with a stub bpy and no job access in isolated CPython. Commit 5d56454f999804d51afc8ba0b92fa03d846010ec sets sys.dont_write_bytecode before project imports. Require the entire expected fixed inventory before and immediately after every child. No cache exception or deletion. Update the protected-refusal line to 22. Runtime initialization caches are separate from the fixed source tree.
- **P1 predicted transcript mismatch.** The pinned 3.13 traceback.py (3f8fb3f0cc0f88f105c78b456451be09924f04ddeccf796b0cd81f87f63dcccd) suppresses caret lines for a single name assigned a complete call. Its reviewed _should_show_carets helper evaluated offline with host instruction offsets returned false for inspect(root) at columns 9–22, true for the conditional raise at 31–94 and true for #19 main() at 0–6. Oracle b08559fbfee1ca302f2c07fbecf23dea5abc845e failed against the old matcher (log 41e83398c3d934ac6c726ad4f264aabf58f8888775cf29b1d216bffe256c4507). f0eb84d requires only the predicted line and rejects the former extra caret. Both future exception traces still require actual measurement.
- **PM-05 integration blocker.** Direct probe parsing was applied to the wrapped stream. Red ee51a51 rejected the verbatim PM marker plus reconstructed Cloud payload and accepted the missing marker in all six preparations. Initial test setup incorrectly intercepted the references writer. Corrected red uses its geo delegate. Final combined red log f3b1075a6f7d6a623532857b76982b2a56aa7fa2933f59dc6125e16ed9ae47ad. Commit 5d56454 requires the exact wrapper prefix with LF at byte zero, successful integer exit, no transport failure and a 64 KiB bound including the prefix. The remainder and separate stderr pass the unchanged direct validator, with Linux required. All ENG-004–009 preparation callers covered including ENG-009 delegation. No wrapper, containment settings, standalone parser or Windows probe exception changed. Nine affected script hashes refreshed. No real generator was invoked by the test doubles.
- **Regression.** Run python -B -m unittest -v tests.test_contained_probe tests.test_fixed_imports tests.test_shared_probe tests.test_windows_inspection tests.test_windows_profile tests.test_native_logs tests.test_restart_integrity with repository and src on the import path. Local 21/21 passed, log a2219d787aa860313911f49d2ef617dba3d7b3ff6fa39c46f1cff17e15214b12. Full suite and exact revision hashes in #21.

### Cloud evidence request

The authentic marker is from PM. The remainder was reconstructed from the ENG-005 Cloud identity and fixed exporter. [Requested private report replay](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/21#issuecomment-7733583805). The raw report is unavailable in this session. Run the following offline on the retained report from the approved Cloud lab, using the corrected review tree, with the absolute private path supplied as sys.argv[1]. Do not publish the command record or local paths.

~~~python
import hashlib, json, sys
from pathlib import Path
from lab.contracts import open_input
from mutation.host import contained_identity, verify_code
verify_code()
with open_input(Path(sys.argv[1]), 2*1024**2) as f:
    raw = f.read(2*1024**2 + 1)
if hashlib.sha256(raw).hexdigest() != "321b67204c62040dabcf348f8ea2e6d3ae86e98e0b3d62a4514905561af2deb0":
    raise ValueError("Wrong capture")
process = json.loads(raw)
identity = contained_identity(process)
print(identity["blender_version"], hashlib.sha256(process["stdout"].encode()).hexdigest())
~~~

Separately repeat actual contained ENG-004 visual/recovery on the pinned Cloud binary and applicable visual-only regressions. Preserve independent results and evidence under the prior trial head. Exclude composite and product generators, third-party code, production data and physics. No Cloud execution or replay credit for local tests.

## PM disposition requested â€¢ one trusted ENG-003/004 group

Approve or return one fresh corrected group at the new exact tested head recorded in #21. Keep the prior quarantine intact. Repeat the initial read only to verify the cache fix in the integrated group. No blanket execution grant. One manual non-admin invocation only after independent review. Zero spend. Use the approved Windows AMD64 CPython 3.12.10 SHA-256 4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a and 6,514-file lab runtime, 875004391 bytes. Blender 5.3.1 build 6dba84d904e6 SHA-256 ec3f3c8b219a91de7bd6afe48d2e5dd46ce2b4e39d057b9ce6a39ba6a2df6820. Embedded Python 3.13.13. Require clean tracked and untracked inventory, exact Git tree and reviewed paths only, no local overlay. Validate runtime TREE and SIZES in lab/windows_profile.py. Supervisor lab/windows_inspection.py SHA-256 55817aab9776d27a11b017a7cfa8f7515a3abd9839da2e71378282bc5541c859 and shared staging lab/windows_native.py 863375cef21efdfb7e2209876cf47ae80ff83e8526ad2eb64fba4824845d9f3f.

Run from the private STAB06 closure checkout with TEMP, TMP and TMPDIR set to the lab temporary directory and the full approved interpreter path substituted for python.

~~~text
python -I -B -S -c "import os,sys; sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),'src')]; from lab.windows_inspection import reviewed_inspection; print(reviewed_inspection())"
~~~

1. Validate the unique #19 verified receipt 55e5373c59be21ec1c9eac145ade2ab8130f1057052495ab30304ce4f1143865. Use only copies of its 94,456-byte nominal project cdc148357e9d05640a954559e85585d430e9a5877bffb7547903552bd09d079c. No prior output overwrite or original opened by Blender. Local precheck at 133fad1 verified actual Windows handles and bytes for all 19 fixed inputs and the source and copy. Receipt a6f3501931119165bb0f181d2151d4de01b3cc48db32d4357d8cddc59b6adb6c. The new probe parser accepted the retained #19 probe transcript bcef90c9d842a4f3b5b07f1d346b37f20780f20eb5f9a5b3a1aab0b764f2a4d3 offline.
2. Fresh runtime, quarantine and version probe, then exactly seven sequential processes. Inspect the saved project against the 22/31/10/20 oracle and separately require exit 17 with only the bounded geometry error at 21 vertices. Create and independently inspect guard001. Use one synthetic signed journal authorization for stations 4â€“6 at spans 6.7/7.2/6.8 m. Save a candidate with an additional +0.25 m at the first protected vertex. Require independent refusal, exit 17, only protected_stored_semantics, and a clean authorized diff after removing exactly this fault in memory. Independently reopen a new checkpoint copy and require byte and semantic equality, candidate quarantine and recovery_verified. No promotion.
3. Use only factory startup, offline mode, disabled auto-execution, one thread, private per-process configuration and working directories. Two processes maximum concurrently, 4 GiB job, 60 CPU seconds per process, 60 wall seconds and 64 KiB merged diagnostics per launch, 16 MiB per artifact, 96 MiB transaction scan, 256 MiB aggregate checked case files. Runtime and probe caches outside that sum. Post-stage accounting cannot enforce a disk quota. Trusted fixtures only. No OS network-denial, general sandbox, malicious input or power-loss certification.
4. Stop and retain quarantine on any unexpected transcript, path, hash, count, timing, PID or journal result. Both exception traces are predictions tested with synthetic strings. Reconcile actual raw lines independently before accepting any result. No automatic retry. Retain project copies, raw logs, snapshots, approvals, local synthetic key and journal privately. Publish only sanitized digests and counts. No extension loading, composite scene or product generator. No modification of production, active doctrine or services.

### STAB-03/06 • unresolved recovery blocks further claims

At 78ea8e628278ee838bd469d2e8f24fe2a30fa6dd both independent synthetic cases failed on Windows. After the host exited with a saved candidate and the checkpoint was replaced with mismatching synthetic bytes, recovery correctly recorded blocked. The store then admitted a transaction against that fixture with either a previously issued unused approval or a fresh approval. No production dispatcher route or promotion was involved. The earlier combined experiment admitted the first and masked the second behind an unfinished transaction. Separate journals isolate each outcome.

The shared claim transaction now distinguishes a terminal failure from a successful recovery. Deny further claims for the same fixture before consuming an approval or adding a transaction. Preserve the explicit policy error through rollback. Keep the failed evidence, stop work on that fixture and escalate for independent disposition. No override, automatic retry, in-place repair or clearing of a block is provided. The check is scoped to the authenticated journal. It cannot prevent rollback of the entire store, prove identity or replace an external witness.

Reproduce with python -B -m unittest -v tests.test_restart_integrity tests.test_mutation tests.test_stab_records tests.test_closure_denials tests.test_windows_inspection from the checkout with src and the checkout on the import path. Windows 3.12.10 red log SHA-256 770bea77850b57a5df34215693e523c8d0403f93492862b904dd516197faddb1. Corrected focused log cc99c809177529cdffecb6840ad0feed8b1c13b71191429f1630114fc2e0cdef, 44 passed and two platform skips. The earlier argument-order error did not run any tests.

Real child process exits at code 86 after checkpoint, after candidate and before review exercise operating system lock release, durable SQLite state, independent parent reread, checkpoint hash, recovery record and replay denial. JSON test doubles represent source and candidate and simulate Blender stage and inspection. No Blender execution, physical power loss or native project recovery claim. A separate fixture remains available. See PR #21 for the resulting head and complete suite.

## Separate gates

Use the [RFC 8032 Â§7.1](https://www.rfc-editor.org/rfc/rfc8032#section-7.1) public vectors in tests/test_crypto_preparation.py with a verifier that returns None on success and raises ValueError for invalid signatures. Require both vectors, altered message, public key and signature, and noncanonical scalar denial. Windows provider intake, execution and integration remain separate decisions. No claim that an unavailable-provider test verifies native signatures.

Rehashed inert text copies against local review manifests. All 18 Edit Mesh Tools entries match (manifest afa584428b1c0627a8a2bc220b2b0e08bcaeb1fde70e12c00e5dd01e5b1e5bed). Local offset module f5dbf8601cce9b25c90a01d340fe16f57c50e3a2029a7358348b608487c25c84 now matches the reviewed upstream digest. Length module af7379d7062c4dfdeebb625ce6a251da491a9353e6701934d18f8159d086cdad uses ambiguous concatenation at two sites. Ordered pairs (1,234) and (12,34) collide. Retain multi-edge exclusion pending a reviewed upstream fix. All five separate LoopTools and partial UniV entries match manifest bf8a650f98ff03ec255ddf810dc4788f6c78977cef4eafc87dd62ed6dfee929c. UniV Straight calls angle-based unwrap. No imports, operator qualification, complete archive provenance, redistribution or activation implied.

ENG-005â€“009 groups remain sequenced in the owner packet. Check native adapter behavior before extending it. Cloud must independently requalify the applicable integrated visual-only paths with its approved runtime. Preserve prior accepted evidence at its historical heads. No STAB-10 exit while independent controls, final platform, governance recovery and pilot gates remain open.

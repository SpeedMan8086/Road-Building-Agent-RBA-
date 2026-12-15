# STAB-06 • PM corrections for independent review

**HOLD.** This section supersedes the historical submissions below. Draft #18 compares with the unmerged #17 overlay. No activation, self-merge, new operational capability or production access.

PM review 6344803972 covered 908f5c0b7f1430d961a048b981584f72a309b355. Windows engineering tested corrected commit **93349e2e6e4b17f27a82b0a47b8c0101cfc5074e**, tree b54b88c7a0d48bca635e802f3bd1483854b27d39. See [structured history and evidence](STAB-006_WINDOWS.json) and [CI 49484732721](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49484732721). Issue #14 records the separate report commit and its checks. The active package remains read-only with North Star 1.0.0 and thirteen unchanged hashes.

| Installed Python | Discovered | Passed | Skipped | Failed |
|---|---:|---:|---:|---:|
| Local Windows 3.12.10 | 227 | 208 | 19 | 0 |
| Hosted Windows 3.12.10 | 227 | 213 | 14 | 0 |
| Hosted Linux 3.12.14 | 227 | 223 | 4 | 0 |

Both hosted logs confirm the tested revision. Linux ran the symlink substitution oracle, POSIX controls and Linux synthetic crypto. Windows ran the junction, replacement and Job Object cases. Hosted Windows ran five symlink cases unavailable under local privileges. See the ledger for all skip names. These results confer no Windows native crypto qualification.

## Findings and checks

The d0234a8 oracles precede corrections. The original CLI failed on byte metadata, invalid TOML values were retained, and a same-directory entry replaced between validation and reading was accepted. An isolated mock of the old preflight copied all 131072 mismatching bytes before denial. The stale structured report failed the reviewed-revision test. Some new test interfaces were absent at red, recorded separately from behavioral failures. Additional custody tests at 0c06f62 preceded the staging correction.

1. **PM-01** • 3bbad68 checks supported field types and UTF-8 byte lengths. Only bounded integer version sequences, strings and typed manifest lists reach the JSON encoder. Malformed records retain unavailable status without metadata. Complete serialization is limited to 4 MiB before writing. The publisher flushes and syncs a private same-directory file then links it exclusively to the destination. Unsupported link publication fails closed. Test 55308fb and fix b407032 preserve entries with empty optional documentation or attribution. Static inventory of 169 files yielded 166 parsed, one syntax failure and two invalid versions. Two invalid-escape warnings were observed. No third-party imports or code edits.
2. **PM-02** • 3bbad68 rejects links before descending into modules and compares original, opened and final file identity. A bounded 512 KiB snapshot feeds the parser. Tests cover hardlinks, replacement by another regular file, Linux symlink substitution and Windows directory junctions. These application checks still rely on trusted parent directories and cannot isolate hostile same-user processes.
3. **PM-03** • 133b8e5 validates canonical relative names and duplicate aliases, exact sizes, file count, aggregate and pinned bytes. Caps are 127372248 bytes per runtime file and 875004391 bytes total, plus the separate 708-byte probe and 65536-byte log. The job begins before staging. Oversized inputs fail before destination creation. Growth cannot exceed the declared copy length. Windows handles deny writes and deletion of verified staged files and prevent directory renames through child exit. Workspaces begin quarantined. Only successful validation changes the marker. Never reuse a stage. The dedicated parent allows three retained stages in the single-supervisor model. Preserve interrupted runs and obtain separate disposition before further attempts.
4. **PM-04** • The ledger now separates the original submission, reviewed 908f5c0 baseline, corrected code tree, native run, raw log hashes and hosted results. The test checks retention of the reviewed baseline. Final publication is linked through #14 to avoid hashing a report containing its own commit.

## Reproduction and limits

Use the approved environment below. From the private source checkout run the installed Python interpreter with `scripts/check.py` and the installed `rba --repository .`. For focused tests use `python -B -m unittest tests.test_stab06_pm tests.test_stab06_custody` with only the reviewed source and src paths on PYTHONPATH. At d0234a8 use the same PM module without the later custody module. The 131072-byte mock used a disposable root, an index entry with an incorrect digest, substituted host and probe identities, and a mocked process launch that was never called. Do not launch the old staging implementation on live inputs.

For the renewed probe use the original approved private runtime-final.json bytes and the same host and executable pins. Derive private/runtime-sizes.json only after each of the 6514 file hashes matches that index. Serialize the same names mapped to exact byte lengths with Python `json.dumps(sizes, sort_keys=True, separators=(',', ':')).encode()` and no trailing newline. Compare SHA-256 against the fixed SIZES constant. Never update the pin to accept a local difference. Run `python -B -S -m lab.windows_profile` with the reviewed base interpreter. Native probe 133b8e5 exited zero with Windows Blender 5.3.1, embedded 3.13.13 and auto-execution disabled. The probe code is unchanged in the tested tree. Independent post-exit reread confirmed the staged probe and all runtime hashes. Blender created 273 cache files in that disposable stage. Retained size was 882837595 bytes including generated files.

The copy budget limits staged inputs. It does not impose a filesystem quota on generated caches or prevent creation of arbitrary new names by another same-user process. No hostile input qualification. The shared Linux diagnostic weakness was routed to STAB-04/09 in [Issue #14](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/issues/14#issuecomment-7726562034). Preserve the traceback regression during that separate change.

## Isolation decision still required

Read-only checks did not establish an approved VM manager, licensed guest or verified patch currency. Private findings and the precise CEO decision package remain outside Git. Prefer a separately licensed, patched, disposable Windows guest. No network adapter, host drives, clipboard, shared integration or passthrough. Provide immutable reviewed inputs, separate standard-user worker, supervisor and verifier, bounded virtual storage and sanitized offline evidence transfer. No system changes authorized.

Before geometry, independently test denial of restricted synthetic file access, absent network route, child limits and cleanup, timeout, log overflow, memory exhaustion and scratch quota. Interrupt only a synthetic worker during save. Require restart, rejected partial output, byte-identical recovery, distinct-process reopen, sentinel and semantic checks, and replay denial. Preserve failures. PM review and exact CEO authorization precede these worker runs. Windows geometry and recovery, add-on execution and native crypto remain open. No pilot F or physics automation.

---

## Historical submission retained for traceability


**HOLD.** Qualification branch only. No merge, deployment, operational grants or governance activation. Compare against #17, never merge that overlay. Local operator reviewed the source, isolated a separate clone with no hardlinks and kept the original main checkout clean. Git fsck and live ls-remote succeeded. The initial checkout tracked main 04c98be74963094f7e7599cd1ed0f0bf177ece74. PR heads #11–13, #15–17 agreed with Issue #14. See STAB-006_WINDOWS.json for exact inputs, build identities and log hashes. No change to the thirteen governing hashes, Linux binary manifest, archived doctrine, candidate release or dispatcher.

## Follow-up • Windows probe bounds and CI

The first review package below records the edc72ee submission. This addendum supersedes its probe log limitation and CI trigger status. No change to approval gates.

- W5 P1, Windows engineering. At ba5f79bacbc68c98b57fbe2aec28d41a1c59a2c5 the synthetic duplicate auto-execution field was accepted when its last value was false. Code review also found a second index read after hashing and unbounded disk logging before the size check. The new snapshot and capture tests required missing interfaces. Pre-correction unittest log SHA-256 c3b3dcf40afd1296a00dd186394740aef4f9eb65d77836755bbf5540510244f5.
- 5124bbd0ff7822bed608b125fd7d8cad8e48dd17 rejects duplicate probe keys, hashes and parses one bounded snapshot, and caps combined output during execution. Real synthetic child tests cover 65536 bytes, overflow and timeout. The fresh job-bound Blender 5.3.1 probe exited zero, auto-execution disabled, log SHA-256 000bfeef0b3ae2b814a2cd5929d268cb1524955b3dfeefc79365f58aeb9ed02c. Only the probe stream is capped. Filesystem quotas, network isolation and independent review remain open.
- 78cd2629c4d0201b3cd3cb9c82e355ec73568316 extends the existing read-only workflow push filter to this qualification branch. No runner, dependency or permission changes. Local installed Python suite passed 192 of 210 with the same 18 skips. Log SHA-256 028ef60a738134b3cc04d38b03820e098d946282a5fd40c1792beb8931902db2. Hosted status and exact report-head evidence belong in Issue #14.

## Evidence and defects

| Windows run | Passed | Error | Skipped |
|---|---:|---:|---:|
| #17 ffdf2f4 installed baseline | 182 | 1 | 17 |
| 775e3f0 after W1/W2 | 185 | 0 | 18 |
| 194cf80 with W4 oracle | 187 | 1 | 18 |
| 3041ebd after W4 | 188 | 0 | 18 |
| 7a40361 final tested code | 189 | 0 | 18 |

Windows engineering owns corrections. PM independently reproduces and dispositions. No skipped qualification is credited.

- **W1 P1**. The original workspace test unconditionally created a symlink. The byte bound ran, then Windows raised 1314. Preserved the negative check on capable hosts, split the bound and symlink tests, skip only that Windows error in the split case. Oracle 9e213cd and correction 775e3f0. Actual junction denied and sibling preserved. Five symlink cases still need an authorized capable runner. Four tests require POSIX modes or Linux containment and nine need the reviewed Linux OpenSSL backend. Native Windows crypto and migration remain unavailable.
- **W2 P1**. The inventory compared a dotted suffix with an undotted literal. Extension metadata was silently empty. Synthetic manifest failed at 9e213cd, passed at 775e3f0. A second oracle at 2fcbfd0 reproduced UTF-8 BOM rejection. 7a40361 decodes Python metadata with utf-8-sig. No third-party imports. Static scan of approved installation roots found 169 candidate files, 168 parsed without syntax errors. Counts include paired manifests and modules. Two invalid escape warnings. One legacy module failed syntax parsing on line 229 under 3.12. No third-party correction or execution. LoopTools 4.7.7 and UniV 4.0.0 manifests declare GPL-2.0-or-later and GPL-3.0-or-later respectively. No declared wheels observed there. Edge Tools identity, operator contexts, enabled state, license/source review, dependencies, exporter and add-on behavior remain unqualified.
- **W3 P1**. A local copy omitted a directly imported Cycles DLL (0xC0000135). Two later attempts exited zero despite missing built-in Python modules. After CEO-authorized renewal, reconciled the internal modules and verified a clean probe. No changes to the workstation installation. The original version parser accepts a mixed traceback and version record in isolation. Regression bb18d07 and separate Windows preflight c1f59f1 reject unexpected output, build/path mismatch and nonzero exit. PM should coordinate equivalent combined-stream checks for other platforms. Existing Cloud runner unchanged.
- **W4 P1**. All script file hashes matched independently. Full chain at 194cf80 raised incomplete mutation pins before execution. Windows path separators differed from JSON keys in four hosts. 3041ebd uses the existing ENG-008/009 POSIX key format and updates only the corresponding four engineering host digests. Complete chain, including bridge, now validates. No geometry algorithm or permission changes.

A real Windows Job Object owner was killed with a live synthetic child. The held child handle signalled within five seconds. The same job configuration successfully ran the fixed native Blender probe. The job limits active processes to two, committed job memory to 4 GiB and per-process user CPU to 60 seconds. A 60-second subprocess timeout is separate. Only cleanup and nominal startup were exercised. Offline mode is an application flag. No filesystem or network security boundary, disk quota, privileged service, crash durability or hostile input claim. The preflight reads at most 65537 log bytes after exit but does not cap on-disk writes. No geometry passed through this probe.

## Reproduction in a privately authorized Windows lab

Use a new private clone named source with sibling private, tmp, engineering_artifacts, logs, synthetic_fixtures and runtime directories. Keep inventories, local paths, all generated binaries and raw logs off Git. Use the exact reviewed 64-bit interpreter. From source in PowerShell, set $py to its verified path and $wheel to the verified private setuptools wheel. Check the SHA-256 values against the evidence first.

```powershell
$env:TEMP=$env:TMP=$env:TMPDIR=(Resolve-Path ..\tmp).Path
$env:PYTHONNOUSERSITE='1'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH=''
$env:SOURCE_DATE_EPOCH='1700000000'
$env:PIP_CONFIG_FILE='nul'
$env:PIP_NO_CACHE_DIR='1'
$env:PIP_DISABLE_PIP_VERSION_CHECK='1'
& $py -I -B -m venv ..\venv
$v=(Resolve-Path ..\venv\Scripts\python.exe).Path
& $v -I -m pip install --no-index --no-deps $wheel
& $v -I -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir ..\private .
& $v -I -m pip install --no-index --no-deps ..\private\rtp_rba-0.3.1-py3-none-any.whl
& $v -I -m pip check
& $v scripts/check.py
& ..\venv\Scripts\rba.exe --repository .
```

Stop on nonzero exit. Installed wheel was built from ffdf2f4. Branch changes affect engineering-only sources and tests. The read-only package stayed identical. For static metadata use scripts/inventory_local_addons.py with repeated --root approved metadata directories and --output a new private file. No inference of authorization from file presence.

For the probe use only the separately approved private runtime and private/runtime-final.json. Index format is a sorted Python json.dump dictionary of relative POSIX names to lowercase SHA-256, default separators and no terminal newline. It covers 6514 files from the installation, including blender.exe, blender_cpu_check.dll, python3.dll, python313.dll, ucrtbase.dll, cycles_kernel_oneapi_aot.dll, blender.crt, blender.shared and 5.3. Omit user profiles, top-level 5.3/extensions, datafiles/assets, templates_py, caches, projects, debug and command files. Include built-in Python files in _bpy_internal/{addons,assets,extensions} and the bundled glTF material extensions. Private index bytes must exactly match the pinned digest. Never repin an unexpected tree. Run `& $py -B -S -m lab.windows_profile` from source with PYTHONPATH set to the absolute src and source directories only. Each launch copies only indexed files into a new lab directory and verifies their hashes before use. The observed installation and its file digests establish no official archive provenance.

## Remaining independent gates

1. PM and platform security review of the separate Windows profile and a restricted worker environment. The preserved Cloud runner correctly denies the Windows executable. No approval bypass. Require enforced file and network isolation, output/storage limits, trusted custody, timeout, interruption and restart evidence before protected workers. Independent review requested on #14. No workstation controls changed.
2. After review, port and qualify the fixed visual runners. Require ENG-002 nominal save, independent reopen and coordinate_shift exit 17. ENG-003 must preserve both fixture hashes. ENG-004–009 require protected sentinel rejection, checkpoint byte and semantic recovery and exact receipt lineage. Host unit tests for recovery ran. Actual Windows Blender geometry and recovery are **NOT RUN**. No physics automation, production assets or pilot F.
3. PM to arrange Linux and Windows CI on the reviewed changes. The existing workflow targets main. This branch compares directly with #17 to avoid presenting unrelated changes for merge. No hosted checks inferred. Add-on source and execution require separate scope. Windows crypto needs an independently reviewed backend. All STAB-001 external dependencies and stabilization hold remain.

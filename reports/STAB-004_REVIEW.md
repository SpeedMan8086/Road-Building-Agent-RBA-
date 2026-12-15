# Issue #14 • STAB-04 bounded readers

Engineering submission for independent review. STAB-004_QUALIFICATION.json records exact code revisions, implementation files, raw evidence hashes and live doctrine. Only the two review files supplement that implementation.

On 3ef4c50 run PYTHONPATH=src python -m unittest discover -s tests -p test_stab_inputs.py. Four failing assertions including subtests, exact byte ceiling already enforced on static files.

* 04a P0. A second directory entry for the same file passed both hash and JSON preflight. Private input identity could be aliased. No demonstrated unauthorized production access.
* 04b P1. Exponent overflow became infinity despite rejection of literal Infinity. A 5,000-level array was accepted here and may exhaust recursion on other builds. The JSON reader previously reopened after checking file size without a read cap.

11b5a24 checks link count, reparse flag, regular mode and size, compares opened identity, uses no-follow and nonblocking open where available, bounds the actual read, rejects overflow and enforces depth 64 with controlled recursion denial. Only two engineering script digests changed. All four tests passed. Decoder depth validation follows bounded decoding. This still requires trusted roots and process memory limits.

Linux Python 3.12.14, setuptools 84.2.1. Run SOURCE_DATE_EPOCH=1700000000 python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir artifacts/stab . then python -m pip install --no-index --no-deps artifacts/stab/*.whl in a fresh virtual environment. Run python scripts/check.py and rba --repository . from the repository root. All 148 tests passed and thirteen active pins verified. Combined Blender results and exact PR CI are tracked under #14.

## Platform security decision required

The host must still trust parent directories, script pins, same-user state and worker binaries. File descriptors narrow exposure only for the modified readers. Separate opens for copies, source admission, Blender and SQLite, races on ancestor paths, writes during reads, Windows reparse/ACL behavior, dynamic libraries, descendants and native parsers remain outside hostile-input assurance. Require a security-reviewed disposable VM with separate worker identity, immutable allowlisted code and input mounts, private quota-bound scratch only, network denied, no custody mount, restricted inherited handles, process-tree supervision and independent readback. Require PM tests for link exchange, external resource attempts, memory/disk/output exhaustion, worker and host termination and cleanup. With separate approval, disconnect only a disposable VM at checkpoint, write, validation and journal commit, then restart from durable storage and compare bytes, semantics and monotonic witness. Deny promotion on uncertainty. No infrastructure change or power cut performed.

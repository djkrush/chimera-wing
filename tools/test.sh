#!/usr/bin/env bash
# The full suite: every test folder, the Python tool tests, and the bot tests under their own deadline.
# Read the last line: RESULT: PASS, FAIL or HUNG. develop is pushed only on PASS.
set -euo pipefail
cd "$(dirname "$0")/.."
exec "${PYTHON:-python}" tools/test_fast.py --full "$@"

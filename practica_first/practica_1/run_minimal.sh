#!/usr/bin/env bash
set -e
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
exec bash ./run.sh --vfs minimal_vfs --prompt "minimal$ " --script test_minimal.txt

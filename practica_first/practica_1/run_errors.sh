#!/usr/bin/env bash
set -e
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
exec bash ./run.sh --vfs multi_vfs --prompt "errors> " --script test_errors.txt

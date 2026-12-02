#!/usr/bin/env bash
set -e
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
mkdir -p deep_vfs/level1/level2/level3
exec bash ./run.sh --vfs deep_vfs --prompt "deep_vfs> " --script test_deep.txt

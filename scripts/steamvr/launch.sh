#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail

if (( $# < 2 )); then
    echo "Usage: $0 /path/to/Unity /path/to/project [Unity arguments...]" >&2
    exit 2
fi
editor=$1
project=$2
shift 2
layer=$(cd "$(dirname "$0")" && pwd)
runtime=${LINUXXR_RUNTIME:-"$HOME/.local/share/Steam/steamapps/common/SteamVR/steamxr_linux64.json"}

for file in "$runtime" "$layer/force.json" "$layer/force.so"; do
    if [[ ! -r "$file" ]]; then
        echo "Cannot read $file. See docs/STEAMVR.md." >&2
        exit 1
    fi
done

export LINUXXR_RUNTIME="$runtime"
export VK_ADD_LAYER_PATH="$layer${VK_ADD_LAYER_PATH:+:$VK_ADD_LAYER_PATH}"
export VK_INSTANCE_LAYERS="VK_LAYER_LOCAL_timeline${VK_INSTANCE_LAYERS:+:$VK_INSTANCE_LAYERS}"
exec "$editor" -force-vulkan -projectPath "$project" "$@"

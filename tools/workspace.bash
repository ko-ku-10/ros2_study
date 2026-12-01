#!/usr/bin/env bash
set -eo pipefail
cd -- "$(dirname -- "$0")/.."

task="$1"
shift
if [[ "$task" == build ]]; then
    export CMAKE_BUILD_PARALLEL_LEVEL=2
    exec colcon build --symlink-install --executor sequential "$@"
fi

if [[ ! -f install/local_setup.bash ]]; then
    echo '先に pixi run build を実行してください。' >&2
    exit 1
fi
source install/local_setup.bash

case "$task" in
    demo)
        exec ros2 launch patrol_lab patrol.launch.py "$@"
        ;;
    check)
        exec python tools/check.py "$@"
        ;;
    *)
        echo "Unknown workspace task: $task" >&2
        exit 2
        ;;
esac

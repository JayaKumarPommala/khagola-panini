#!/usr/bin/env bash
set -euo pipefail
# targets file, test-class list, output trace, output statuses
test "$#" -eq 4
: "${PVM_JAVA:?}" "${PVM_CLASSPATH:?}" "${PVM_AGENT_JAR:?}" "${PVM_LAUNCHER_CLASSES:?}" "${PVM_TEST_ROOT:?}" "${PVM_WORKDIR:?}"
export KHAGOLA_PVM_TARGETS="$1"
test ! -e "$3"
test ! -e "$4"
cd "$PVM_WORKDIR"
exec "$PVM_JAVA" -Xmx512m "-javaagent:$PVM_AGENT_JAR=$3" \
  -cp "$PVM_CLASSPATH:$PVM_LAUNCHER_CLASSES" khagola.pvm.LauncherMain "$PVM_TEST_ROOT" "$4" "$2"

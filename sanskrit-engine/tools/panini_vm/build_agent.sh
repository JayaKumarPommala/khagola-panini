#!/usr/bin/env bash
# Build the observation-only agent and JUnit launcher using the pinned build's classpath.
set -euo pipefail
test "$#" -eq 2
: "${PVM_JAVA:?}" "${PVM_CLASSPATH:?}"
tools="$(cd "$(dirname "$0")" && pwd)"
asm="$(realpath "$1")"
out="$(realpath -m "$2")"
mkdir -p "$out/agent-classes" "$out/launcher-classes"
(cd "$out/agent-classes"; "${PVM_JAVA%/java}/jar" xf "$asm"; rm -f module-info.class)
"${PVM_JAVA%/java}/javac" -cp "$asm" -d "$out/agent-classes" "$tools/TraceAgent.java"
printf 'Premain-Class: khagola.pvm.TraceAgent\n' > "$out/manifest.mf"
"${PVM_JAVA%/java}/jar" cfm "$out/trace-agent.jar" "$out/manifest.mf" -C "$out/agent-classes" .
"${PVM_JAVA%/java}/javac" -cp "$PVM_CLASSPATH" -d "$out/launcher-classes" "$tools/LauncherMain.java"

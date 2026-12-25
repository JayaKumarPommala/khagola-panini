# PaniniVM reference execution

A fourth, optional reference interface for typed grammar-rule tests, distinct
from the three Vidyut interfaces and from our native Python handlers.

## Provenance and build

- Upstream: [kaushalbx/PaniniVM](https://github.com/kaushalbx/PaniniVM/tree/deea87b6f3e58978203d44d0ddaacc8ec7bbf4c2), revision
  `deea87b6f3e58978203d44d0ddaacc8ec7bbf4c2`, Apache-2.0.
- Source archive SHA-256:
  `41dc00544ca7ebb9f66301adbfa1755c6f7294fc19a784cc6d1e718b99ea2b96`.
- Upstream Kotlin 2.4.10, Gradle 9.1.0, JDK 25.0.5.1+2, ASM 9.8.
- Build a clean isolated copy of that revision. Only the Gradle settings
  are replaced, to exclude unrelated IDE/CLI/execution modules. Rule and
  test source files remain unchanged. Dependency repository configuration
  may need adaptation to the local environment.

From the engine repository, with an absolute `ENGINE` path to this directory,
the following describes the reproducible build (normal Gradle/Maven network
access is needed on a fresh installation):

```sh
# Download and verify the pinned archive before extracting it.
curl -fL https://codeload.github.com/kaushalbx/PaniniVM/tar.gz/deea87b6f3e58978203d44d0ddaacc8ec7bbf4c2 -o pvm.tar.gz
printf '%s  %s\n' 41dc00544ca7ebb9f66301adbfa1755c6f7294fc19a784cc6d1e718b99ea2b96 pvm.tar.gz | sha256sum -c -
tar -xzf pvm.tar.gz
cd PaniniVM-deea87b6f3e58978203d44d0ddaacc8ec7bbf4c2
cp "$ENGINE/tools/panini_vm/settings.grammar.gradle.kts" settings.gradle.kts
# Set JAVA_HOME to the pinned JDK; use a local Gradle 9.1.0.
export PVM_CLASSPATH_FILE="$PWD/khagola-classpath.txt"
gradle :ashtadhyayi:testClasses :ashtadhyayi:khagolaClasspath \
  -I "$ENGINE/tools/panini_vm/classpath.init.gradle" --max-workers=1
export PVM_JAVA="$JAVA_HOME/bin/java"
export PVM_CLASSPATH="$(cat "$PVM_CLASSPATH_FILE")"
export PVM_WORKDIR="$PWD/ashtadhyayi"
export PVM_TEST_ROOT="$PVM_WORKDIR/build/classes/kotlin/test"
# Use the ASM 9.8 jar from the Gradle 9.1.0 distribution.
"$ENGINE/tools/panini_vm/build_agent.sh" "$GRADLE_HOME/lib/asm-9.8.jar" "$PWD/khagola-observer"
export PVM_AGENT_JAR="$PWD/khagola-observer/trace-agent.jar"
export PVM_LAUNCHER_CLASSES="$PWD/khagola-observer/launcher-classes"
export KHAGOLA_PVM_REPLAY="$ENGINE/tools/panini_vm/replay.sh"
cd "$ENGINE"
python -m sanskrit_engine.pvm_reference
```

The observation-only ASM agent intercepts the concrete `apply(context)`
method's return. It does not change the return, switch cases, assertions or
test data. It requires an actual true `matches(context)`, a successful
applied derivation change with different grammatical snapshots, or an
explicit formed compound/assigned role/case result from the typed API.
Pure heading/stage flags, unmatched rules, declared IDs, metadata tests
without execution, unchanged derivation state and failed or aborted tests
do not qualify. Scope/semantic inputs remain those in the pinned tests.

Witness lines are Base64-encoded UTF-8 fields (not executable code):
canonical ID, source text, exact upstream test method, result class,
input snapshot, and returned output snapshot. Phase-only/trace-only
changes are not included in snapshots. Every accepted line was seen in
two independently launched JVMs, with its test invocation successful in
both. The live replay invokes the exact pinned upstream test classes
again and rejects missing/changed traces or failed witnesses. NFC,
whitespace and joiner normalization are the only source-text adjustments;
no replacement of different sūtra wording or IDs. The `collect_witnesses.py`
tool intersects successful observation sets, excludes already covered
IDs and emits one shortest stable witness per new ID.

The new data is bounded reference-test evidence, not a general PaniniVM
request adapter, a translation of the sūtras, a complete Sanskrit engine,
or independent validation against the Kāśikā/Mahābhāṣya. The pinned tests
contain the original semantic contexts; the replay script cannot be used
as an unconstrained derivation service.

## Checkpoint 0.25.0 — measured results

| Evidence | Result |
|---|---:|
| Initial targeted suite, independent run 1 / 2 | 375 / 375 passed |
| Expanded extra suite, independent run 1 / 2 | 563 / 563 passed |
| Exact repeated event rows before source/ID exclusion | 1,206 |
| New distinct source-aligned IDs | 104 |
| Typed compound formations | 70 |
| Observable derivation-state changes | 34 |
| Final live witness replay | 104 of 104 |
| Final replay test classes | 29 |
| Final replay upstream tests | 245 of 245 passed |

No PaniniVM results were added to the native-handler count. The baseline
Vidyut source audit still has 270 remaining quoted-ID hints, of which 203
have exact source alignment; 1,452 remaining IDs lack an exact quoted
identifier in that Rust source. These are search hints, not execution
proof. Next work prioritizes native typed rules and targeted witness
search rather than treating the remaining catalogue entries as mapped.

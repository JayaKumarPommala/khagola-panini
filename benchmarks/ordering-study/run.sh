#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 setup.py
python3 optimize.py
python3 generate.py
cc -O3 -std=c11 -Wall -Wextra check_generated.c -o /tmp/order-check
/tmp/order-check
node wasm.cjs | tee wasm-results.json
cc -O3 -std=c11 -Wall -Wextra immediates.c -o /tmp/order-immediates
/tmp/order-immediates | tee native-results.txt
cc -O3 -std=c11 -Wall -Wextra batch.c -o /tmp/order-batch
/tmp/order-batch > batch.csv
cc -O3 -std=c11 counters.c -o /tmp/order-counters
/tmp/order-counters | tee counters-results.txt
node cache-build.cjs
cc -O3 -std=c11 -fPIC -shared build/original/runtime/kernel.c -lm -o /tmp/order-original.so
cc -O3 -std=c11 -fPIC -shared build/cached/runtime/kernel.c -lm -o /tmp/order-cached.so
cc -O3 -std=c11 -DKH_COUNT -fPIC -shared build/cached/runtime/kernel.c -lm -o /tmp/order-counted.so
python3 check_cache.py | tee cache-counts.json
cc -O3 -std=c11 -Wall -Wextra kernel-bench.c -ldl -o /tmp/order-kernel-bench
/tmp/order-kernel-bench /tmp/order-original.so /tmp/order-cached.so | tee kernel-results.txt
size /tmp/order-{original,cached}.so
cc -O3 -std=c11 -Wall -Wextra dirty-bench.c -o /tmp/kh-dirty
/tmp/kh-dirty | tee dirty-results.txt
python3 rtl-bench.py
mkdir -p /tmp/kh-wasm-build
cp -a source/. /tmp/kh-wasm-build/
(cd /tmp/kh-wasm-build && node compiler/wasm.cjs)
python3 cross-backend.py
node cross-backend.cjs /tmp/kh-wasm-build/generated/kernel.wasm | tee cross-results.json

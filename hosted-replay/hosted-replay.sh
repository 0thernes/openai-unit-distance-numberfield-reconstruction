#!/usr/bin/env bash
set -euo pipefail
mkdir -p "$REPORT" "$SCRATCH"
SCRIPT=$(realpath "$(dirname "$0")")
trap 'rc=$?; printf "exit=%d\n" "$rc" > "$REPORT/final-status.txt"; date -u +%FT%TZ >> "$REPORT/final-status.txt"; exit "$rc"' EXIT
export LC_ALL=C.UTF-8
printf 'GitHub run %s attempt %s\n' "${GITHUB_RUN_ID:-local}" "${GITHUB_RUN_ATTEMPT:-local}" > "$REPORT/runner.txt"
printf 'runner=%s\n' "${RUNNER_NAME:-unknown}" >> "$REPORT/runner.txt"
uname -a >> "$REPORT/runner.txt"
free -h >> "$REPORT/runner.txt"; df -h "$SCRATCH" >> "$REPORT/runner.txt"
# Conservative admission gate, not a benchmark or guarantee of sufficiency.
python3 "$SCRIPT/hosted-preflight.py" resources "$SCRATCH"
cd "$SCRATCH"
curl --fail --location --retry 3 --silent --show-error -o upstream.zip 'https://codeload.github.com/spiderduckpig/planar-unit-distances-1048048/zip/8c5d817589d5ce0c64b8577347da6f4b0590650c'
curl --fail --location --retry 3 --silent --show-error -o tree.json 'https://api.github.com/repos/spiderduckpig/planar-unit-distances-1048048/git/trees/8c5d817589d5ce0c64b8577347da6f4b0590650c?recursive=1'
# Verify exact source archive AND all Git blob identities; don't execute upstream yet.
python3 "$SCRIPT/hosted-preflight.py" source "$SCRATCH" "$REPORT"
curl --fail --location --retry 3 --silent --show-error -o elan.tar.gz 'https://github.com/leanprover/elan/releases/download/v4.5.0/elan-x86_64-unknown-linux-gnu.tar.gz'
printf '797beeb1244d07a6887942f85b32b5c03339c5a69adbb24ffa6ca747eb6bd5e4  elan.tar.gz\n' | sha256sum -c -
mkdir -p elan-install
(cd elan-install; tar -xzf ../elan.tar.gz; ./elan-init -y --default-toolchain none --no-modify-path)
export PATH="$HOME/.elan/bin:$PATH"
cd upstream
elan toolchain install leanprover/lean4:v4.35.0-rc2
lean --version | tee "$REPORT/lean-version.txt"
grep -Fq '11acb17' "$REPORT/lean-version.txt"
# Keep the exact upstream manifest; do not lake update to moving revisions.
/usr/bin/time -v -o "$REPORT/cache-time.txt" timeout 80m lake exe cache get 2>&1 | tee "$REPORT/cache.log"
python3 "$SCRIPT/hosted-preflight.py" dependencies "$SCRATCH/upstream" "$REPORT"
/usr/bin/time -v -o "$REPORT/build-time.txt" timeout 200m lake build Challenge Solution 2>&1 | tee "$REPORT/build.log"
# Challenge deliberately contains the comparator placeholder. Only Solution is fresh-replayed.
/usr/bin/time -v -o "$REPORT/fresh-time.txt" timeout 150m lake env leanchecker --fresh -v Solution 2>&1 | tee "$REPORT/fresh.log"
# Independent proof-check of the exact Challenge header in the Solution environment.
# This is an additional standard kernel wrapper, not Palomar Comparator itself.
/usr/bin/time -v -o "$REPORT/wrapper-time.txt" timeout 10m lake env lean AuditReplay.lean 2>&1 | tee "$REPORT/axioms.log"
python3 "$SCRIPT/hosted-preflight.py" axioms "$REPORT"
python3 "$SCRIPT/hosted-preflight.py" dependencies "$SCRATCH/upstream" "$REPORT"
printf '%s\n' 'PASS: exact source pins, Challenge header wrapper, Solution fresh Lean checker and named standard axiom audit.' > "$REPORT/conclusion.txt"

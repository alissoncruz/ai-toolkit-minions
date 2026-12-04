#!/usr/bin/env bash
# Sync into temporary projects and check packs, manifest ownership, and check-sync.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SYNC="$ROOT/scripts/sync-into-project.sh"
CHECK="$ROOT/scripts/check-sync.sh"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP" "$ROOT/packs/secretfixture"' EXIT

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

need_file() {
  [[ -f "$1" ]] || fail "falta $1"
}

no_file() {
  [[ ! -e "$1" ]] || fail "não devia existir $1"
}

need_out() {
  local file="$1"
  local text="$2"
  grep -F -q -e "$text" "$file" || fail "não achei '$text' em $file"
}

no_out() {
  local file="$1"
  local text="$2"
  if grep -F -q -e "$text" "$file"; then
    fail "achei '$text' em $file"
  fi
}

run_ok() {
  local dest="$1"
  shift
  mkdir -p "$dest"
  "$SYNC" "$dest" "$@" >"$dest.out"
}

run_fail() {
  local dest="$1"
  shift
  mkdir -p "$dest"
  if "$SYNC" "$dest" "$@" >"$dest.out" 2>"$dest.err"; then
    fail "devia falhar: $dest $*"
  fi
}

echo "ok: núcleo sem pack"
CORE="$TMP/core"
run_ok "$CORE"
need_file "$CORE/.cursor/rules/engineering.mdc"
need_file "$CORE/.cursor/skills/plan-feature/SKILL.md"
need_file "$CORE/.cursor/skills/code/SKILL.md"
need_file "$CORE/.cursor/hooks/model-cost-guard.py"
need_file "$CORE/.cursor/hooks/secret-scan.py"
need_file "$CORE/.cursor/hooks/secret-rules.toml"
need_file "$CORE/.cursor/hooks/secret-scan-git.sh"
need_file "$CORE/.cursor/skills/secret-scan/SKILL.md"
need_file "$CORE/.cursor/hooks.json"
need_file "$CORE/.cursor/templates/PLAN.md"
need_file "$CORE/.cursor/templates/secret-scan.yml"
no_file "$CORE/.github/workflows/secret-scan.yml"
need_file "$CORE/.cursor/minions.json"
no_file "$CORE/.cursor/rules/java.mdc"
no_file "$CORE/.cursor/rules/maven.mdc"
no_file "$CORE/.cursor/skills/add-module/SKILL.md"
no_file "$CORE/features.log"
need_out "$CORE.out" "pedido: nenhum"
need_out "$CORE.out" "aplicado: nenhum"
need_out "$CORE.out" "sugestão: nenhum"
if grep -R -F "com.atendeai" "$CORE/.cursor" >/dev/null; then
  fail "núcleo sincronizado contém com.atendeai"
fi
"$CHECK" "$CORE" >"$CORE.check"
need_out "$CORE.check" "cursor copy matches toolkit"

echo "ok: python"
PY="$TMP/python"
run_ok "$PY" --pack python
need_file "$PY/.cursor/rules/python.mdc"
need_file "$PY/.cursor/packs/python/pack.json"
no_file "$PY/.cursor/packs/python/secret-rules.toml"
no_file "$PY/.cursor/rules/java.mdc"
need_out "$PY/.cursor/packs/python/pack.json" "pytest"
need_out "$PY.out" "pedido: python"
need_out "$PY.out" "aplicado: python"
"$CHECK" "$PY" >/dev/null

echo "ok: typescript"
TS="$TMP/typescript"
run_ok "$TS" --pack typescript
need_file "$TS/.cursor/rules/typescript.mdc"
need_file "$TS/.cursor/packs/typescript/pack.json"
need_out "$TS/.cursor/packs/typescript/pack.json" "npm test"
no_file "$TS/.cursor/rules/java.mdc"
"$CHECK" "$TS" >/dev/null

echo "ok: java e maven"
JM="$TMP/java-maven"
run_ok "$JM" --pack java --pack maven
need_file "$JM/.cursor/rules/java.mdc"
need_file "$JM/.cursor/rules/maven.mdc"
need_file "$JM/.cursor/packs/java/pack.json"
need_file "$JM/.cursor/packs/maven/pack.json"
no_file "$JM/.cursor/rules/atende.mdc"
no_file "$JM/.cursor/skills/add-module/SKILL.md"
if grep -R -F "com.atendeai" "$JM/.cursor" >/dev/null; then
  fail "java+maven contém com.atendeai"
fi
"$CHECK" "$JM" >/dev/null

echo "ok: java-hexagonal puxa java"
JH="$TMP/hex"
run_ok "$JH" --pack java-hexagonal
need_file "$JH/.cursor/rules/java.mdc"
need_file "$JH/.cursor/rules/architecture.mdc"
no_file "$JH/.cursor/rules/maven.mdc"
no_file "$JH/.cursor/rules/atende.mdc"
need_out "$JH.out" "aplicado: java java-hexagonal"
if grep -F "com.atendeai" "$JH/.cursor/rules/architecture.mdc" >/dev/null; then
  fail "architecture.mdc contém com.atendeai"
fi
"$CHECK" "$JH" >/dev/null

echo "ok: atende"
AT="$TMP/atende"
run_ok "$AT" --pack atende
need_file "$AT/.cursor/rules/java.mdc"
need_file "$AT/.cursor/rules/maven.mdc"
need_file "$AT/.cursor/rules/architecture.mdc"
need_file "$AT/.cursor/rules/atende.mdc"
need_file "$AT/.cursor/skills/add-module/SKILL.md"
need_file "$AT/.cursor/skills/add-use-case/SKILL.md"
need_file "$AT/.cursor/templates/atende/AGENTS.project.md"
need_out "$AT/.cursor/rules/atende.mdc" "com.atendeai"
if grep -F "com.atendeai" "$AT/.cursor/rules/maven.mdc" >/dev/null; then
  fail "maven.mdc contém com.atendeai"
fi
need_out "$AT.out" "pedido: atende"
need_out "$AT.out" "aplicado: java maven java-hexagonal atende"
"$CHECK" "$AT" >/dev/null

echo "ok: pack desconhecido não escreve"
BAD="$TMP/bad"
mkdir -p "$BAD"
run_fail "$BAD" --pack nao-existe
no_file "$BAD/.cursor/minions.json"
need_out "$BAD.err" "pack desconhecido: nao-existe"

echo "ok: detect não grava"
DET="$TMP/detect"
mkdir -p "$DET/src"
echo "<project/>" >"$DET/pom.xml"
echo "class App {}" >"$DET/src/App.java"
run_ok "$DET" --detect
no_file "$DET/.cursor/minions.json"
need_out "$DET.out" "sugestão: java maven"
no_out "$DET.out" "java-hexagonal"
no_out "$DET.out" "atende"

echo "ok: detect --apply grava java e maven"
APP="$TMP/apply"
mkdir -p "$APP/src"
echo "<project/>" >"$APP/pom.xml"
echo "class App {}" >"$APP/src/App.java"
run_ok "$APP" --detect --apply
need_file "$APP/.cursor/rules/java.mdc"
need_file "$APP/.cursor/rules/maven.mdc"
no_file "$APP/.cursor/rules/atende.mdc"
need_out "$APP.out" "pedido: java maven"
"$CHECK" "$APP" >/dev/null

echo "ok: sync sem flag não aplica a sugestão"
PLAIN="$TMP/plain"
mkdir -p "$PLAIN/src"
echo "<project/>" >"$PLAIN/pom.xml"
echo "class App {}" >"$PLAIN/src/App.java"
run_ok "$PLAIN"
need_out "$PLAIN.out" "sugestão: java maven"
need_out "$PLAIN.out" "aplicado: nenhum"
no_file "$PLAIN/.cursor/rules/java.mdc"
"$CHECK" "$PLAIN" >/dev/null

echo "ok: re-sync remove só o que o manifesto possui"
RE="$TMP/resync"
run_ok "$RE" --pack python
mkdir -p "$RE/.cursor/rules"
echo "regra do projeto" >"$RE/.cursor/rules/custom.mdc"
run_ok "$RE" --core-only
need_file "$RE/.cursor/rules/custom.mdc"
need_file "$RE/.cursor/rules/engineering.mdc"
no_file "$RE/.cursor/rules/python.mdc"
no_file "$RE/.cursor/packs/python/pack.json"
"$CHECK" "$RE" >/dev/null
run_ok "$RE" --pack atende
need_file "$RE/.cursor/rules/atende.mdc"
need_file "$RE/.cursor/rules/custom.mdc"
run_ok "$RE" --pack python
no_file "$RE/.cursor/rules/atende.mdc"
no_file "$RE/.cursor/skills/add-module/SKILL.md"
need_file "$RE/.cursor/rules/python.mdc"
need_file "$RE/.cursor/rules/custom.mdc"
"$CHECK" "$RE" >/dev/null

echo "ok: legado para sem flag"
LEG="$TMP/legacy"
mkdir -p "$LEG/.cursor/rules"
echo "old" >"$LEG/.cursor/rules/java-hexagonal.mdc"
run_fail "$LEG"
need_out "$LEG.err" "cópia antiga encontrada"
need_out "$LEG.err" "--pack atende"
no_file "$LEG/.cursor/minions.json"
run_ok "$LEG" --core-only
no_file "$LEG/.cursor/rules/java-hexagonal.mdc"
need_file "$LEG/.cursor/rules/engineering.mdc"
"$CHECK" "$LEG" >/dev/null

echo "ok: hooks.json alheio não é sobrescrito"
HOOK="$TMP/hooks"
mkdir -p "$HOOK/.cursor"
echo "{ \"custom\": true }" >"$HOOK/.cursor/hooks.json"
run_fail "$HOOK"
need_out "$HOOK.err" "hooks.json do destino difere"
need_out "$HOOK/.cursor/hooks.json" "custom"
no_file "$HOOK/.cursor/minions.json"

echo "ok: check-sync falha se o arquivo sincronizado mudar"
MUT="$TMP/mut"
run_ok "$MUT" --pack go
echo "quebra" >>"$MUT/.cursor/rules/go.mdc"
if "$CHECK" "$MUT" >"$MUT.check" 2>"$MUT.err"; then
  fail "check-sync devia falhar"
fi
need_out "$MUT.err" "arquivo divergiu: rules/go.mdc"

echo "ok: gradle só avisa e sugere a linguagem"
GR="$TMP/gradle"
mkdir -p "$GR/src/main/java"
echo "class App {}" >"$GR/src/main/java/App.java"
echo "plugins {}" >"$GR/build.gradle.kts"
run_ok "$GR" --detect
need_out "$GR.out" "sugestão: java"
need_out "$GR.out" "não há pack gradle"
no_out "$GR.out" "maven"
no_file "$GR/.cursor/minions.json"

echo "ok: _template e --apply sozinho falham"
run_fail "$TMP/template" --pack _template
need_out "$TMP/template.err" "pack desconhecido: _template"
no_file "$TMP/template/.cursor/minions.json"
run_fail "$TMP/apply-only" --apply
need_out "$TMP/apply-only.err" "--apply só vale junto com --detect"

echo "ok: pack com secret-rules"
FIX="$ROOT/packs/secretfixture"
rm -rf "$FIX"
mkdir -p "$FIX"
cat >"$FIX/pack.json" <<'EOF'
{
  "name": "secretfixture",
  "kind": "language",
  "requires": [],
  "commands": {"test": null, "lint": null, "build": null}
}
EOF
cat >"$FIX/secret-rules.toml" <<'EOF'
[[rules]]
id = "fixture-marker"
description = "marcador de teste"
service = ""
regex = "FIXTUREMARKER_[A-Z]{8}"
EOF
SR="$TMP/secret-rules"
run_ok "$SR" --pack secretfixture
need_file "$SR/.cursor/hooks/secret-scan.py"
need_file "$SR/.cursor/templates/secret-scan.yml"
need_file "$SR/.cursor/packs/secretfixture/secret-rules.toml"
need_out "$SR/.cursor/packs/secretfixture/secret-rules.toml" "fixture-marker"
no_file "$SR/.github/workflows/secret-scan.yml"
"$CHECK" "$SR" >/dev/null
rm -rf "$FIX"

echo "ok: núcleo do toolkit sem termo de stack"
HITS="$(grep -R -n -E -e 'atendeai' -e 'Atende' -e 'pom\.xml' -e 'pytest' -e 'go test' -e 'npm test' \
  "$ROOT/.cursor" "$ROOT/templates/AGENTS.project.md" || true)"
if [[ -n "$HITS" ]]; then
  echo "$HITS" >&2
  fail "núcleo contém termo de stack"
fi

echo "test-sync: ok"

#!/usr/bin/env bash
# verify_models.sh: keyless check of every BeatAPI reference in MODEL_REGISTRY.md
# against POST https://api.beatapi.io/v1/capabilities/inspect, writing results to
# ./brand/creative-stack.md. Never touches ./brand/stack.md (owned by start-here).
#
# Usage:   bash scripts/verify_models.sh    (no API key required)
# Exit:    0 = all references ready/runnable, 1 = one or more failed, 2 = setup problem
set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REGISTRY="$SCRIPT_DIR/../references/MODEL_REGISTRY.md"
if [ -z "${STACK_FILE:-}" ]; then
  if [ -f "./brands/active" ]; then
    ACTIVE_SLUG="$(tr -d '[:space:]' < ./brands/active)"
    if [[ "$ACTIVE_SLUG" =~ ^[A-Za-z0-9][A-Za-z0-9._-]{0,80}$ ]] && [[ "$ACTIVE_SLUG" != *".."* ]]; then
      STACK_FILE="./brands/${ACTIVE_SLUG}/creative-stack.md"
    else
      STACK_FILE="./brand/creative-stack.md"
    fi
  else
    STACK_FILE="./brand/creative-stack.md"
  fi
fi
API="https://api.beatapi.io/v1/capabilities/inspect"

if [ ! -f "$REGISTRY" ]; then
  echo "ERROR: registry not found at $REGISTRY" >&2
  exit 2
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 is required to parse BeatAPI inspect responses." >&2
  exit 2
fi

MODELS="$(awk '/^```models$/{f=1;next} /^```$/{f=0} f && NF' "$REGISTRY")"
if [ -z "$MODELS" ]; then
  echo "ERROR: no \`\`\`models block found in $REGISTRY" >&2
  exit 2
fi

REG_VERSION="$(grep -E '^registry_version:' "$REGISTRY" | head -1 | awk '{print $2}')"
TODAY="$(date +%Y-%m-%d)"
PASS=0
FAIL=0
ROWS=""

printf '%-36s %-10s %s\n' "REFERENCE" "STATUS" "PRICE"
printf '%-36s %-10s %s\n' "---------" "------" "-----"

while IFS= read -r ref; do
  [ -z "$ref" ] && continue
  BODY="$(curl -sS --max-time 15 -X POST "$API" \
    -H "Content-Type: application/json" \
    -H "User-Agent: BeatCMO/1.0" \
    -d "{\"reference\":\"$ref\"}" 2>/dev/null || echo "")"
  PARSED="$(python3 - "$BODY" <<'PYEOF'
import json, sys
raw = sys.argv[1]
if not raw.strip():
    print("FAIL\tnetwork error")
    sys.exit(0)
try:
    d = json.loads(raw)
except Exception:
    print("FAIL\tinvalid JSON")
    sys.exit(0)
c = d.get("data") if isinstance(d.get("data"), dict) else d
rd = c.get("readiness")
if rd in ("ready", "runnable"):
    pr = c.get("pricing") or {}
    tiers = pr.get("tiers") or []
    if tiers:
        p = f"from ${tiers[0].get('price_usd')} ({len(tiers)} tiers)"
    elif pr.get("price_usd") is not None:
        p = f"${pr.get('price_usd')} / {pr.get('unit', 'call')}"
    else:
        p = pr.get("summary") or "see inspect"
    print(f"PASS ({rd})\t{p}")
else:
    err = (d.get("error") or {}).get("message") or rd or "not ready"
    print(f"FAIL\t{err}")
PYEOF
)"
  STATUS="$(printf '%s' "$PARSED" | cut -f1)"
  PRICE="$(printf '%s' "$PARSED" | cut -f2-)"
  if [[ "$STATUS" == PASS* ]]; then
    PASS=$((PASS + 1))
  else
    FAIL=$((FAIL + 1))
  fi
  printf '%-36s %-10s %s\n' "$ref" "$STATUS" "$PRICE"
  ROWS="$ROWS| \`$ref\` | $STATUS | $PRICE |
"
done <<EOF
$MODELS
EOF

echo
echo "Result: $PASS pass / $FAIL fail"

mkdir -p "$(dirname "$STACK_FILE")"
{
  echo "# BeatAPI Creative Stack Status"
  echo
  echo "Last verified: $TODAY (registry_version ${REG_VERSION:-unknown}, scripts/verify_models.sh)"
  echo
  echo "| BeatAPI Reference | Status | Price |"
  echo "|-------------------|--------|-------|"
  printf '%s' "$ROWS"
  echo
  if [ "$FAIL" -gt 0 ]; then
    echo "**$FAIL reference(s) FAILED.** Run \`POST https://api.beatapi.io/v1/capabilities/search\`"
    echo "to find current BeatAPI references, update \`references/MODEL_REGISTRY.md\`, and re-run."
  else
    echo "All references ready on BeatAPI. Safe to run \`/creative\`."
  fi
} > "$STACK_FILE"

echo "Wrote $STACK_FILE"
[ "$FAIL" -eq 0 ] && exit 0 || exit 1

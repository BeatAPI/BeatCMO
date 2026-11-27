#!/usr/bin/env bash
# check_banned.sh [dir] — fail if private paths, real-looking ad IDs, upstream leftovers,
# or displaced third-party API references appear in the BeatCMO repository.
#   1. legacy internal/upstream markers
#   2. privacy terms: external PRIVACY_TERMS_FILE (optional, outside repo) + local machine paths
#   3. real-looking ad account / conversion IDs
#   4. public repo hygiene: upstream brand leftovers, hallucinated CLI/domains, displaced vendor keys
set -uo pipefail
ROOT="${1:-.}"
EXCL=(
  --exclude-dir=.git
  --exclude-dir=internal
  --exclude-dir=node_modules
  --exclude-dir=__pycache__
  --exclude-dir=.pytest_cache
  --exclude-dir=outputs
  --exclude-dir=results
  --exclude-dir=dist
  --exclude-dir=brands
  --exclude-dir=brand
  --exclude-dir=campaigns
  --exclude-dir=output
  --exclude-dir=raw
  --exclude=PROVENANCE.md
  --exclude=check_banned.sh
  --exclude=LICENSE
  --exclude=THIRD_PARTY_NOTICES.md
  --exclude=CHANGELOG.md
)
FAIL=0

PAT='brain_|hermes|HERMES-INTEGRATION|BRAIN_API_KEY|BM_API_KEY|boring_marketing|llm_mentions|brightdata|coming soon|[-]{2}James'
if grep -rniE "${EXCL[@]}" --exclude=test_banned.py "$PAT" "$ROOT"; then
  echo "BANNED TERMS FOUND"
  FAIL=1
fi

# Always block macOS user absolute paths regardless of any external PRIVACY_TERMS_FILE.
DEFAULT_PATH_RE='/Users/[A-Za-z0-9._-]+'
if grep -rniE "${EXCL[@]}" --exclude=test_banned.py "$DEFAULT_PATH_RE" "$ROOT"; then
  echo "LOCAL USER ABSOLUTE PATH FOUND"
  FAIL=1
fi

# Privacy terms. Optional private client/internal term lists live OUTSIDE the published
# repository via PRIVACY_TERMS_FILE (defaults to gitignored internal/privacy-terms.env),
# which may set PRIV_I (case-insensitive) and PRIV_S (case-sensitive).
# Parsed strictly as data (key=value), NEVER executed via shell `source`.
PRIV_I='a^'
PRIV_S='a^'
TERMS="${PRIVACY_TERMS_FILE:-$(cd "$(dirname "$0")/../.." && pwd)/internal/privacy-terms.env}"
if [[ -f "$TERMS" ]]; then
  EXT_PRIV_I="$(python3 -c '
import pathlib, sys
p = pathlib.Path(sys.argv[1])
val = ""
for raw in p.read_text(encoding="utf-8", errors="ignore").splitlines():
    line = raw.strip()
    if not line or line.startswith("#"):
        continue
    if line.startswith("export "):
        line = line[7:].lstrip()
    if "=" not in line:
        continue
    k, v = line.split("=", 1)
    if k.strip() == "PRIV_I":
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in ("\"", "\x27"):
            v = v[1:-1]
        val = v
sys.stdout.write(val)
' "$TERMS")"
  EXT_PRIV_S="$(python3 -c '
import pathlib, sys
p = pathlib.Path(sys.argv[1])
val = ""
for raw in p.read_text(encoding="utf-8", errors="ignore").splitlines():
    line = raw.strip()
    if not line or line.startswith("#"):
        continue
    if line.startswith("export "):
        line = line[7:].lstrip()
    if "=" not in line:
        continue
    k, v = line.split("=", 1)
    if k.strip() == "PRIV_S":
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in ("\"", "\x27"):
            v = v[1:-1]
        val = v
sys.stdout.write(val)
' "$TERMS")"
  [[ -n "$EXT_PRIV_I" ]] && PRIV_I="$EXT_PRIV_I"
  [[ -n "$EXT_PRIV_S" ]] && PRIV_S="$EXT_PRIV_S"
fi
if grep -rniE "${EXCL[@]}" --exclude=test_banned.py "$PRIV_I" "$ROOT" || grep -rnE "${EXCL[@]}" --exclude=test_banned.py "$PRIV_S" "$ROOT"; then
  echo "PRIVATE NAME OR LOCAL PATH FOUND"
  FAIL=1
fi

# Ad account IDs (act_) and Google Ads conversion IDs (AW-). Placeholders must look fake.
IDS="$(grep -rnoE "${EXCL[@]}" --exclude=test_banned.py '(act_|AW-)[0-9]+' "$ROOT" | grep -vE ':(act_|AW-)(1234567890|123456789|12345678|1234567|123456|12345|1234|123|0+)$')"
if [[ -n "$IDS" ]]; then
  echo "$IDS"
  echo "REAL-LOOKING AD ACCOUNT OR CONVERSION ID FOUND (use act_<id>, act_123 or AW-123456789 as placeholders)"
  FAIL=1
fi

# Strict public hygiene checks across ALL docs and skills (including README files).
HYGIENE_RE='Boring Marketing|BoringSiteAudit|BORING_INSTALL_HOME|BMS_NPX_TEST|boringfunnels|thevibemarketer|hartlineplumbing|Hartline Plumbing|hartline\.test|1,000 credits a month|\$50 minimum top-up|sends the right people to Boring|open\.beatapi\.io|@beatapi/cli|beatapi-ai/skills|marketing_studio_video|Genjutsu|40\+ stock avatars|REPLICATE_API_TOKEN|FIRECRAWL_API_KEY|EXA_API_KEY|DATAFORSEO_LOGIN|DATAFORSEO_PASSWORD|SCRAPECREATORS_API_KEY|TREG_TOKEN|HF_API_KEY_ID|HF_API_KEY_SECRET|GOOGLE_PLACES_API_KEY|ANTHROPIC_API_KEY|OPENAI_API_KEY|ELEVENLABS_API_KEY|HEYGEN_API_KEY|COMPOSIO_API_KEY|Firecrawl|ScrapeCreators|Higgsfield|ElevenLabs|HeyGen|Composio|Exa\.ai|replicate\.com'
HYGIENE="$(grep -rniE "${EXCL[@]}" --exclude=test_banned.py "$HYGIENE_RE" "$ROOT")"
if [[ -n "$HYGIENE" ]]; then
  echo "$HYGIENE"
  echo "UPSTREAM LEFTOVER OR DISPLACED THIRD-PARTY API REFERENCE FOUND"
  FAIL=1
fi

# Upstream repo slug / client-report blocklist words checked outside MIT attribution & report gate list.
LEGACY="$(grep -rniE "${EXCL[@]}" --exclude=README.md --exclude=README.zh-CN.md --exclude=test_banned.py --exclude=check_client_html.py 'boringmarketing|DataForSEO' "$ROOT")"
if [[ -n "$LEGACY" ]]; then
  echo "$LEGACY"
  echo "LEGACY BRAND OR DISPLACED VENDOR NAME FOUND (use BEATAPI_API_KEY / BeatAPI capabilities instead)"
  FAIL=1
fi

[[ $FAIL -eq 0 ]] && echo "banned-terms OK"
exit $FAIL

#!/bin/bash
# Runs the tests tagged smoke first, and the rest only when every smoke test passed. Exits
# with the exit code of the last catcli it ran. -i runs only the tests with the tag, -e all
# the others. The settings are the ones of run-tests.sh.
set -u

CAT_ENV_FILE="${CAT_ENV_FILE:-$HOME/.config/cat-examples/cat.env}"
CATCLI="${CATCLI:-/usr/local/bin/catcli}"
CAT_EXAMPLES="${CAT_EXAMPLES:-$(cd "$(dirname "$0")/../.." && pwd)}"

# Without the key file, the key stored for this user is used. set -a exports every variable
# the file defines.
if [ -r "$CAT_ENV_FILE" ]; then
    set -a
    . "$CAT_ENV_FILE"
    set +a
fi

PROJECT="integrations/cron/pipeline-tests.cat.yaml"

cd "$CAT_EXAMPLES" || exit 1
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) start"
"$CATCLI" run -p "$PROJECT" -i smoke -l Error
code=$?
if [ "$code" -eq 0 ]; then
    "$CATCLI" run -p "$PROJECT" -e smoke -l Error
    code=$?
fi
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) catcli exit code $code"
exit $code

#!/bin/bash
# Runs the migration tests of every wave that is done. Run it from cron, every night while the
# migration lasts, or by hand right after a wave: it takes the number of the last finished
# wave as its argument, or reads it from the file named by WAVE_FILE.
#
#   run-after-wave.sh 2       the tests of the plan and of waves 1 and 2
#
# The tests carry the tags plan and wave-1, wave-2, ...; -i runs the tests that have at least
# one of the tags. Tests of a wave that has not started would fail for the right reason and
# bury the news, so they are left out until the wave is done.
# The exit code is the one of catcli: 0 when every test passed, 10 when one did not.
set -u

CAT_ENV_FILE="${CAT_ENV_FILE:-$HOME/.config/cat-examples/cat.env}"
CATCLI="${CATCLI:-/usr/local/bin/catcli}"
CAT_EXAMPLES="${CAT_EXAMPLES:-$(cd "$(dirname "$0")/../../../.." && pwd)}"
PROJECT="${PROJECT:-sample-projects/migration/real/migration.cat.yaml}"
WAVE_FILE="${WAVE_FILE:-$HOME/.config/cat-examples/migration-wave-done}"

# The file holds the license key (Enterprise plan: a run from cron is an autonomous run) and
# every connection of the project. set -a exports every variable the file defines.
if [ -r "$CAT_ENV_FILE" ]; then
    set -a
    . "$CAT_ENV_FILE"
    set +a
fi

wave_done="${1:-$(cat "$WAVE_FILE" 2>/dev/null)}"
case "$wave_done" in
    ''|*[!0-9]*) echo "usage: $0 <number of the last finished wave>" >&2; exit 2 ;;
esac

tags="plan"
for ((w = 1; w <= wave_done; w++)); do
    tags="$tags,wave-$w"
done

cd "$CAT_EXAMPLES" || exit 1
echo "$(date -Is) start, tags: $tags"
"$CATCLI" run -p "$PROJECT" -i "$tags" -l Error
code=$?
echo "$(date -Is) catcli exit code $code"
exit $code

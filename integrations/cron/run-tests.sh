#!/bin/bash
# Runs the insurance sample project and exits with CAT's exit code: 0 when every test
# passed, 10 when one did not. cron starts a job with almost no environment, so everything
# the run needs is set here.
#
#   CAT_ENV_FILE  a file with the line CAT_LICENSE_KEY=<your key>, readable by you only
#                 (default: ~/.config/cat-examples/cat.env)
#   CATCLI        the full path of catcli (default: /usr/local/bin/catcli)
#   CAT_EXAMPLES  the folder of this repository (default: two folders above this script)
set -u

CAT_ENV_FILE="${CAT_ENV_FILE:-$HOME/.config/cat-examples/cat.env}"
CATCLI="${CATCLI:-/usr/local/bin/catcli}"
CAT_EXAMPLES="${CAT_EXAMPLES:-$(cd "$(dirname "$0")/../.." && pwd)}"

# CAT reads CAT_LICENSE_KEY itself. Without the file, the key stored for this user is used:
# the one `catcli instance --setLicenseKey` saves. set -a exports every variable the file defines.
if [ -r "$CAT_ENV_FILE" ]; then
    set -a
    . "$CAT_ENV_FILE"
    set +a
fi

cd "$CAT_EXAMPLES" || exit 1
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) start"
"$CATCLI" run -p sample-projects/insurance/tests/insurance.cat.yaml -l Error
code=$?
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) catcli exit code $code"
exit $code

#!/bin/sh
# Uses Adobe's own CLI only on the disposable original copy. One still at a time.
set -eu
cd "$(dirname "$0")/.."
CLI=${AERENDER:-/Applications/Adobe After Effects 2027/aerender}
OM=${TEMPLATE:-Последовательность TIFF с альфа-каналом}
D=$PWD/experiments/adobe
render_still() {
  "$CLI" -project "$D/$1.aep" -comp FunkoPD -s "$2" -e "$2" -OMtemplate "$OM" \
      -output "$D/$3_[####].tif" -mfr OFF 40 -close DO_NOT_SAVE_CHANGES -sound OFF > "analysis/$3-$2.log" 2>&1
  test -s "$D/$3_$(printf %04d "$2").tif"
}
cmp "$D/PD-copy.aep" sources/PD.aep
for frame in 0 80 103; do
    if [ ! -s "$D/FunkoPD_$(printf %04d "$frame").tif" ]; then
        render_still PD-copy "$frame" FunkoPD
    fi
done
if [ -f "$D/metadata-test.aep" ]; then
    render_still metadata-test 80 metadata
fi

#!/bin/zsh
# pack-sensord.sh R: build fuxi-logdump (log relay + fuxi-sensord) and put it into the staged gpuaddon's wifi-bin and TrustCache module 6
set -e; cd /Users/kerfand/UniXNU-Fuxi-iOS27; source ./env.sh; R=$1; K=UniXNU-fuxi/package; W=work/sensord
P=UniXNU/out/fuxi/ios-27.0.1-24A446-v57ap/fuxi/payload/stage/EFI/UniXNU/Payloads; mkdir -p $W/bin
xcrun clang -target arm64e-apple-ios17.0 -isysroot $(xcrun --sdk iphoneos --show-sdk-path) -O2 -g0 -Wall -fobjc-arc -I$K $K/fuxi-logdump.m $K/fuxi-sensord.m \
  $K/SensorsCompass.c $K/SensorsFixed.c -framework Foundation -framework IOKit -o $W/bin/fuxi-logdump
python3 - <<'PY'
import plistlib
keys=['com.apple.private.security.no-container','com.apple.private.logging.admin','com.apple.private.logging.diagnostic','com.apple.private.logging.stream',
 'com.apple.logging.local-store','com.apple.private.hid.client.event-dispatch','com.apple.private.hid.client.event-monitor',
 'com.apple.private.hid.client.service-protected','com.apple.private.hid.client.admin']
open('work/sensord/ent.plist','wb').write(plistlib.dumps(dict({k:True for k in keys},**{'com.apple.security.iokit-user-client-class':['FuxiSpuClient']})))
PY
codesign --force --sign - --pagesize 4096 --identifier org.unixnu.fuxi.logdump --entitlements $W/ent.plist $W/bin/fuxi-logdump
cp $P/kernel.macho.gpuaddon backup/round$R/gpuaddon.before-sensord; cp $P/kernel.macho.trustcache backup/round$R/trustcache.before-sensord
H=$(codesign -dvvv $W/bin/fuxi-logdump 2>&1 | sed -n 's/^CDHash=//p'); echo "cdhash $H"
python3 UniXNU/scripts/addon-add-dir.py backup/round$R/gpuaddon.before-sensord $P/kernel.macho.gpuaddon wifi-bin work/sensord/bin
# trustcache is now a module bundle (count + offsets): append a version-2 module with the CDHash
python3 UniXNU/scripts/trust-append-module.py backup/round$R/trustcache.before-sensord $P/kernel.macho.trustcache "$H"

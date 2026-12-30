#!/usr/bin/env bash
# Compila la versión de pruebas, la abre en un simulador de iPhone, hace capturas y comprueba el resultado.
set -uo pipefail
mkdir -p capturas; A=com.vibesgoagency.nosfalta
NF_PRUEBA=1 npm run sync || exit 1
ID=$(xcrun simctl list devices available -j | python3 -c "import json,sys;d=json.load(sys.stdin)['devices'];l=[(k,x) for k in sorted(d) if 'iOS' in k for x in d[k] if x['name'].startswith('iPhone')];p=[x for k,x in l if k==l[-1][0]];print(next((x for x in p if x['name'].endswith('Pro')),p[0])['udid'])")
xcodebuild -project ios/App/App.xcodeproj -scheme App -configuration Debug -destination "id=$ID" -derivedDataPath build/sim CODE_SIGNING_ALLOWED=NO build > build/sim.log 2>&1 || { tail -60 build/sim.log; exit 1; }
xcrun simctl boot "$ID"; xcrun simctl bootstatus "$ID" -b
xcrun simctl install "$ID" build/sim/Build/Products/Debug-iphonesimulator/App.app || exit 1
xcrun simctl launch --console-pty "$ID" $A > capturas/registro.txt 2>&1 &
foto(){ sleep "$1"; xcrun simctl io "$ID" screenshot "capturas/$2.png"; }
foto 8 1-bienvenida; foto 9 2-lista; foto 7 3-modo-super
for i in $(seq 1 30); do sleep 4; grep -q AUTOPRUEBA capturas/registro.txt && break; done
foto 1 4-autoprueba
grep -A14 AUTOPRUEBA capturas/registro.txt | tee capturas/resultado.txt
grep -q AUTOPRUEBA capturas/resultado.txt && ! grep -q "MAL " capturas/resultado.txt

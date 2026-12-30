#!/usr/bin/env bash
# Instala la versión de pruebas en el emulador, hace capturas y comprueba el resultado.
set -uo pipefail
mkdir -p capturas; A=com.vibesgoagency.nosfalta
adb install -r android/app/build/outputs/apk/debug/app-debug.apk || exit 1
adb logcat -c; adb shell am start -W -n $A/.MainActivity
foto(){ sleep "$1"; adb exec-out screencap -p > "capturas/$2.png"; }
foto 7 1-bienvenida; foto 9 2-lista; foto 7 3-modo-super
for i in $(seq 1 30); do sleep 4; adb logcat -d | grep -q AUTOPRUEBA && break; done
foto 1 4-autoprueba
adb shell input keyevent KEYCODE_BACK; foto 2 5-atras
adb logcat -d | grep -iE "Capacitor|chromium|AndroidRuntime|$A" | tail -400 > capturas/registro.txt
adb logcat -d | grep -A14 AUTOPRUEBA | tee capturas/resultado.txt
adb shell dumpsys package com.google.android.webview | grep -m1 versionName
grep -q AUTOPRUEBA capturas/resultado.txt && ! grep -q "MAL " capturas/resultado.txt

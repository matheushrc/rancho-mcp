#!/usr/bin/env bash
# Puxa do celular, por adb, os APKs do app do Brasão para apps/brasao-android/apk/.
#
# Requer depuração USB ativa e autorizada no aparelho (`adb devices` mostra "device").
# Uso, na raiz do repositório: bash apps/brasao-android/puxar_apk.sh
set -euo pipefail

PACOTE="inovatech.mercafacil.brasao.supmercados"
DESTINO="$(dirname "$0")/apk"

adb get-state >/dev/null
mkdir -p "$DESTINO"
CAMINHOS="$(adb shell pm path "$PACOTE" | sed 's/^package://' | tr -d '\r' || true)"
if [ -z "$CAMINHOS" ]; then
    echo "pacote $PACOTE não está instalado no aparelho" >&2
    exit 1
fi
for caminho in $CAMINHOS; do
    adb pull "$caminho" "$DESTINO/" >/dev/null
    echo "ok $(basename "$caminho")"
done
adb shell dumpsys package "$PACOTE" | grep -m2 -E "versionName|versionCode"

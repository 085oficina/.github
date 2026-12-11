#!/usr/bin/env bash
# Soma as instalações das extensões (VS Code Marketplace + Open VSX) e gera o selo do perfil.
set -euo pipefail
total=0
for ext in reflect-android kit-dev-brasil caret-midnight; do
  vscode=$(curl -sf -X POST 'https://marketplace.visualstudio.com/_apis/public/gallery/extensionquery' \
    -H 'Content-Type: application/json' \
    -H 'Accept: application/json;api-version=7.1-preview.1' \
    -d "{\"filters\":[{\"criteria\":[{\"filterType\":7,\"value\":\"GabrielCordeiro.$ext\"}]}],\"flags\":256}" \
    | jq '[(.results[0].extensions[0].statistics // [])[] | select(.statisticName == "install") | .value] | first // 0 | floor')
  openvsx=$(curl -s "https://open-vsx.org/api/GabrielCordeiro/$ext" | jq ".downloadCount // 0" 2>/dev/null || echo 0)
  echo "$ext: vscode=$vscode openvsx=$openvsx"
  total=$((total + vscode + openvsx))
done
echo "total: $total"
[ "$total" -gt 0 ] || { echo "total zerado, mantendo o selo anterior"; exit 0; }
url="https://img.shields.io/static/v1?label=instala%C3%A7%C3%B5es%20somadas&message=${total}&color=007ACC&style=for-the-badge"
curl -sfL --retry 5 --max-time 30 -o profile/instalacoes.svg.tmp "$url"
mv profile/instalacoes.svg.tmp profile/instalacoes.svg

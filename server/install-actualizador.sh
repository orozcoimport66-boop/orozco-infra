#!/usr/bin/env bash
# Instala el actualizador del motor (lo usa la herramienta actualizar_motor_agentes del conector MCP)
# y actualiza el conector MCP al mismo commit. Uso (root): bash install-actualizador.sh <commit>
set -euo pipefail
REPO="orozcoimport66-boop/orozco-infra"
REF="${1:?Indica el commit}"
[ "$(id -u)" -eq 0 ] || { echo "Ejecuta como root"; exit 1; }
TMP="$(mktemp -d)"
curl -fsSL "https://codeload.github.com/$REPO/tar.gz/$REF" | tar xz -C "$TMP"
SRC="$(find "$TMP" -maxdepth 3 -type d -path '*server/actualizar' | head -1)"
[ -f "$SRC/orozco-actualizar" ] || { echo "No encuentro server/actualizar"; exit 1; }
install -m 750 -o root -g root "$SRC/orozco-actualizar" /usr/local/sbin/orozco-actualizar
install -m 644 "$SRC/orozco-actualizar.path" /etc/systemd/system/orozco-actualizar.path
install -m 644 "$SRC/orozco-actualizar.service" /etc/systemd/system/orozco-actualizar.service
mkdir -p /var/lib/orozco-mcp/actualizar
chown mcp:mcp /var/lib/orozco-mcp/actualizar; chmod 750 /var/lib/orozco-mcp/actualizar
rm -f /var/lib/orozco-mcp/actualizar/peticion.json
systemctl daemon-reload
systemctl enable --now orozco-actualizar.path >/dev/null 2>&1
echo "OK: actualizador instalado"
curl -fsSL -o "$TMP/install-mcp.sh" "https://raw.githubusercontent.com/$REPO/$REF/server/install-mcp.sh"
bash "$TMP/install-mcp.sh" "$REF"
rm -rf "$TMP"
echo "TODO LISTO: Claude ya puede actualizar el motor de agentes desde el conector"

#!/usr/bin/env bash
# Instala o actualiza el motor de agentes (Claude) en el servidor.
# Uso (root): curl -fsSL https://raw.githubusercontent.com/orozcoimport66-boop/orozco-infra/<commit>/server/install-agentes.sh | bash -s <commit>
# La primera vez recoge las claves con un código de un solo uso (Javi las pega en el editor SQL de Supabase)
# y las guarda en /etc/orozco-agentes/env (solo root y el servicio).
set -euo pipefail
REPO="orozcoimport66-boop/orozco-infra"
REF="${1:-${REF:-main}}"
APP=/opt/orozco-agentes
DATA=/var/lib/orozco-agentes
CONF=/etc/orozco-agentes
SUPABASE_URL="https://lhtequkigdilfldnugco.supabase.co"

log()  { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
ok()   { printf '\033[1;32m    OK: %s\033[0m\n' "$*"; }
fail() { printf '\033[1;31m    ERROR: %s\033[0m\n' "$*"; exit 1; }
[ "$(id -u)" -eq 0 ] || fail "Ejecuta como root."
export DEBIAN_FRONTEND=noninteractive

log "1/6 Node.js"
command -v node >/dev/null && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 20 ] || fail "Falta Node 20 o superior (lo instala install-mcp.sh)"
ok "Node $(node -v)"

log "2/6 Usuario sin privilegios 'agentes'"
id agentes >/dev/null 2>&1 || useradd --system --home-dir "$DATA" --shell /usr/sbin/nologin agentes
mkdir -p "$DATA/trabajo" "$CONF"
chown -R agentes:agentes "$DATA"; chmod 750 "$DATA"
ok "agentes solo puede escribir en $DATA"

log "3/6 Claves"
if [ ! -f "$CONF/env" ]; then
  # La consola de Hetzner cambia símbolos al pegar, así que las claves no se teclean aquí:
  # se pegan en el editor SQL de Supabase (en el navegador) junto a un código de un solo uso
  # y el instalador las recoge con ese código. La fila se borra al recogerla y caduca a los 30 minutos.
  [ -r /dev/tty ] || fail "Ejecuta el script desde una terminal"
  CODIGO=""
  while [ "${#CODIGO}" -lt 10 ]; do
    c="$(head -c 64 /dev/urandom | LC_ALL=C tr -dc 'abcdefghjkmnpqrstuvwxyz23456789' | head -c 1)"
    [ -n "$c" ] && [ "$c" != "${CODIGO: -1}" ] && CODIGO="$CODIGO$c"
  done
  PUB="sb_publishable_Npr_iJetGNfb2xLgPQ0lCw_CPpRRRNk"   # clave pública del panel, no da acceso a datos
  printf '\n    Las claves NO se pegan aquí. Abre Supabase > SQL Editor en el navegador, pega esto,\n'
  printf '    sustituye los dos textos en mayúsculas por las claves y pulsa Run:\n\n'
  printf "\033[1;33m    insert into agentes_entrega_claves (codigo, anthropic, supabase) values ('%s', 'CLAVE_ANTHROPIC', 'CLAVE_SUPABASE')\033[0m\n\n" "$CODIGO"
  printf '    Código: \033[1;33m%s\033[0m (caduca en 30 minutos)\n' "$CODIGO"
  JSON=""
  for intento in 1 2 3 4 5; do
    printf '    Cuando lo hayas ejecutado en Supabase, pulsa Enter aquí: '
    read -r _ </dev/tty
    JSON="$(curl -fsS -X POST -H "apikey: $PUB" -H "Content-Type: application/json" -d "{\"p_codigo\":\"$CODIGO\"}" "$SUPABASE_URL/rest/v1/rpc/agentes_recoger_claves" || true)"
    [ -n "$JSON" ] && [ "$JSON" != "null" ] && break
    printf '    \033[1;31mTodavía no encuentro las claves con el código %s. Revisa que el insert se ejecutó bien.\033[0m\n' "$CODIGO"
    JSON=""
  done
  [ -n "$JSON" ] || fail "No he recibido las claves"
  ANTH="$(printf '%s' "$JSON" | node -e 'let d="";process.stdin.on("data",c=>d+=c).on("end",()=>process.stdout.write(JSON.parse(d).anthropic||""))')"
  SUPK="$(printf '%s' "$JSON" | node -e 'let d="";process.stdin.on("data",c=>d+=c).on("end",()=>process.stdout.write(JSON.parse(d).supabase||""))')"
  unset JSON
  case "$ANTH" in sk-ant-*) ;; *) fail "La clave de Anthropic no empieza por sk-ant- (empieza por ${ANTH:0:4}). Vuelve a ejecutar el script." ;; esac
  [ "${#SUPK}" -gt 40 ] || fail "La clave de Supabase parece incompleta. Vuelve a ejecutar el script."
  ( umask 077; printf 'ANTHROPIC_API_KEY=%s\nSUPABASE_URL=%s\nSUPABASE_SERVICE_KEY=%s\n' "$ANTH" "$SUPABASE_URL" "$SUPK" > "$CONF/env" )
  unset ANTH SUPK
  ok "Claves recibidas y borradas de Supabase"
fi
chown root:agentes "$CONF/env"; chmod 640 "$CONF/env"; chmod 750 "$CONF"; chown root:agentes "$CONF"
ok "Claves en $CONF/env (no se muestran)"

log "4/6 Descargando el motor ($REF)"
TMP="$(mktemp -d)"
curl -fsSL "https://codeload.github.com/$REPO/tar.gz/$REF" | tar xz -C "$TMP"
SRC="$(find "$TMP" -maxdepth 2 -type d -name agentes | head -1)"
[ -f "$SRC/motor.mjs" ] || fail "No encuentro agentes/motor.mjs en el repositorio"
mkdir -p "$APP"
cp "$SRC/motor.mjs" "$SRC/package.json" "$SRC/package-lock.json" "$APP/"
cp "$SRC/orozco-agentes.service" /etc/systemd/system/orozco-agentes.service
rm -rf "$TMP"
( cd "$APP" && npm ci --omit=dev --no-audit --no-fund --loglevel=error )
chown -R root:root "$APP"
chmod -R u=rwX,go=rX "$APP"   # el servicio corre como 'agentes' y tiene que poder leer el código
ok "Código en $APP"

log "5/6 Comprobando las claves"
set -a; . "$CONF/env"; set +a
AUTH=(); case "$SUPABASE_SERVICE_KEY" in eyJ*) AUTH=(-H "Authorization: Bearer $SUPABASE_SERVICE_KEY") ;; esac
code=$(curl -s -o /dev/null -w '%{http_code}' -H "apikey: $SUPABASE_SERVICE_KEY" "${AUTH[@]}" "$SUPABASE_URL/rest/v1/agentes?select=id&limit=1")
[ "$code" = "200" ] || fail "Supabase responde $code con esa clave. Borra $CONF/env y vuelve a ejecutar el script."
code=$(curl -s -o /dev/null -w '%{http_code}' -H "x-api-key: $ANTHROPIC_API_KEY" -H "anthropic-version: 2023-06-01" https://api.anthropic.com/v1/models)
[ "$code" = "200" ] || fail "Anthropic responde $code con esa clave. Borra $CONF/env y vuelve a ejecutar el script."
unset ANTHROPIC_API_KEY SUPABASE_SERVICE_KEY
ok "Las dos claves funcionan"

log "6/6 Servicio"
systemctl daemon-reload
systemctl enable orozco-agentes >/dev/null 2>&1
systemctl restart orozco-agentes
sleep 4
curl -fsS http://127.0.0.1:8790/salud >/dev/null || { journalctl -u orozco-agentes -n 30 --no-pager; fail "El motor no responde"; }
ok "Motor funcionando"
free -m | awk 'NR==2{printf "    Memoria: %s MB usados de %s MB\n", $3, $2}'
printf '\n\033[1;32mTODO LISTO.\033[0m\n'

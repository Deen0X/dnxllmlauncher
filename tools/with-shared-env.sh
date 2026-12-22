#!/usr/bin/env bash
# Carga agent-shared.env en el proceso que ejecuta el comando. Nunca imprime valores.
ENV_PATH="${ENV_PATH:-../agent-shared.env}"

if [ ! -f "$ENV_PATH" ]; then
  echo "No existe $ENV_PATH" >&2
  exit 2
fi

set -a
. "$ENV_PATH"
set +a

[ -n "$SSH_PASS" ] && export SSHPASS="$SSH_PASS"

exec "$@"

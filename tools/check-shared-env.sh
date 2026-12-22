#!/usr/bin/env bash
# Muestra solo nombres y estado de las variables. NUNCA imprime valores.
ENV_PATH="${ENV_PATH:-../agent-shared.env}"

if [ ! -f "$ENV_PATH" ]; then
  echo "NO EXISTE: $ENV_PATH"
  exit 2
fi

awk -F= '
  /^[[:space:]]*[A-Za-z_][A-Za-z0-9_]*[[:space:]]*=/ {
    n = $1
    gsub(/[[:space:]]/, "", n)
    v = substr($0, index($0, "=") + 1)
    gsub(/^[[:space:]]+|[[:space:]]+$/, "", v)
    gsub(/^"|"$/, "", v)
    printf "%-24s %s\n", n, (length(v) > 0 ? "CONFIGURADO" : "VACIO")
  }
' "$ENV_PATH"

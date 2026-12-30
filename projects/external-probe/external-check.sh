#!/bin/sh
set -eu
: "${SERVICE_URL:?Defina SERVICE_URL com a URL HTTP do serviço do laboratório}"
status=$(curl --silent --show-error --max-time 5 --output /dev/null --write-out '%{http_code}' "$SERVICE_URL")
case "$status" in
  2??) echo "Serviço disponível (HTTP $status)" ;;
  *) echo "Serviço indisponível (HTTP $status)" >&2; exit 1 ;;
esac

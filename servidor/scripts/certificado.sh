#!/usr/bin/env bash
# Reintenta el certificado HTTPS hasta conseguirlo (máx. 6 horas)
for i in $(seq 1 72); do
  if sudo certbot --nginx -d nosfalta.vibesgoagency.com --non-interactive --redirect >/dev/null 2>&1; then echo "OK $(date)"; exit 0; fi
  echo "fallo $i $(date)"; sleep 300
done

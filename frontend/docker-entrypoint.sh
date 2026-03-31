#!/bin/sh
# Substitui __BACKEND_URL__ no template do nginx e inicia nginx
BACKEND_URL="${BACKEND_URL:-http://api:8000}"
sed "s|__BACKEND_URL__|$BACKEND_URL|g" /etc/nginx/conf.d/default.conf.template > /etc/nginx/conf.d/default.conf
exec nginx -g "daemon off;"

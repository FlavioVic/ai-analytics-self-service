#!/bin/bash
set -e
cd "$(dirname "$0")"

echo "=== Subindo containers (db, api, frontend) ==="
docker compose up --build -d

echo ""
echo "Aguardando API ficar pronta..."
sleep 8

echo "=== Populando banco com dados iniciais ==="
docker compose exec -T api python scripts/seed_database.py || echo "Seed falhou. Tente manualmente: docker compose exec api python scripts/seed_database.py"

echo ""
echo "=== Pronto! ==="
echo "  Frontend:  http://localhost:4200"
echo "  API/docs:  http://localhost:8000/docs"
echo ""
echo "Para ver os logs: docker compose logs -f"

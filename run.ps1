$projectPath = "/home/flaviowsl/ai-analytics-self-service"

Write-Host "=== Subindo containers (db, api, frontend) ===" -ForegroundColor Cyan
wsl -e bash -c "cd $projectPath && docker compose up --build -d"

Write-Host ""
Write-Host "Aguardando API..." -ForegroundColor Yellow
Start-Sleep -Seconds 8

Write-Host "=== Populando banco ===" -ForegroundColor Cyan
wsl -e bash -c "cd $projectPath && docker compose exec -T api python scripts/seed_database.py"

Write-Host ""
Write-Host "=== Pronto! ===" -ForegroundColor Green
Write-Host "  Frontend:  http://localhost:4200"
Write-Host "  API/docs:  http://localhost:8000/docs"

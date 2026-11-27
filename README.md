# Запуск
```bash
gunicorn \
    --workers 2 \
    --bind 0.0.0.0:8000 \
    --access-logfile - \
    --error-logfile - \
    app:app
```
# Тестирование
```
mkdir -p reports

python -m pytest \
    --junitxml=reports/tests.xml \
    --cov=app \
    --cov-report=xml:reports/coverage.xml \
    --cov-report=term
```

# Работа с API
```bash
curl -i http://localhost:8000/health

curl -i http://localhost:8000/ready

curl -X POST http://localhost:8000/api/servers \
    -H "Content-Type: application/json" \
    -d '{
        "hostname": "web-01",
        "ip_address": "192.168.10.10",
        "environment": "prod",
        "status": "active"
    }'

curl http://localhost:8000/api/servers

curl http://localhost:8000/api/stats
```

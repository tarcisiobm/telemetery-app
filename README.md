# App Telemetria

Projeto de estudo demonstrando OpenTelemetry com Python/FastAPI.

## Como rodar

```bash
docker compose up --build
```

## URLs

| Serviço    | URL                               |
| ---------- | --------------------------------- |
| Service A  | http://localhost:8000/search-items |
| Service B  | http://localhost:8001/list-items   |
| Jaeger     | http://localhost:16686             |
| Prometheus | http://localhost:9090              |

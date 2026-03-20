import time
import random
import httpx
from fastapi import FastAPI, HTTPException
from opentelemetry import trace, metrics
from telemetry import config_opentelemetery

app = FastAPI(
    title="Service A - Search", 
    description="Service to search items"
)

config_opentelemetery(app, nome_servico="service-a")
tracer = trace.get_tracer("service-a")
meter = metrics.get_meter("service-a")

meter_items_counter = meter.create_counter(
    name="items_requests_total",
    description="Total number of requests to list items.",
    unit="1",
)

meter_search_duration = meter.create_histogram(
    name="items_request_duration_seconds",
    description="Request time in seconds.",
    unit="s",
)


@app.get("/search-items")
async def search_items(query: str = ""):
    start_time = time.time()
    meter_items_counter.add(1)

    with tracer.start_as_current_span("get_items_service_b") as span:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get("http://service-b:8001/list-items", timeout=5.0)
                response.raise_for_status()
                items = response.json()

            span.set_attribute("http.service_b.status_code", response.status_code)
            span.set_attribute("http.service_b.total_items", items["total"])

        except httpx.HTTPError as e:
            span.set_attribute("error", True)
            span.set_attribute("error.message", str(e))
            raise HTTPException(
                status_code=503, 
                detail="Service B unavailable"
            )

    with tracer.start_as_current_span("search_items") as span:
        items = items["items"]
        found = False
        if query:
            found = search_item(query, items)

        span.set_attribute("items.total", len(items))
        span.set_attribute("items.found", found)
        span.set_attribute("items.search", query or "all")

    duration = time.time() - start_time
    meter_search_duration.record(duration)

    return {
        "items": items,
        "total": len(items),
        "found": found
    }

def search_item(query, items):
    for item in items:
        if query.lower() in item["name"].lower():
            return True
    return False
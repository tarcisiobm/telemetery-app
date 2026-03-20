import time
import random
from fastapi import FastAPI
from opentelemetry import trace, metrics
from telemetry import config_opentelemetery

app = FastAPI(
    title="Service B - Items", 
    description="Service to list items"
)
config_opentelemetery(app, nome_servico="service-b")

tracer = trace.get_tracer("service-b")
meter = metrics.get_meter("service-b")

meter_items_counter = meter.create_counter(
    name="items_requests_total",
    description="Total number of requests to list itemss",
    unit="1",
)

meter_items_duration = meter.create_histogram(
    name="items_request_duration_seconds",
    description="Duration of item requests in seconds",
    unit="s",
)


ITEMS = [
    {"id": 1, "name": "Beyblade", "price": 3500.00},
    {"id": 2, "name": "Bakugan", "price": 150.00},
    {"id": 3, "name": "Tamagochi", "price": 450.00},
    {"id": 4, "name": "Yoyo", "price": 2200.00},
]
TOTAL_ITEMS = len(ITEMS)

@app.get("/list-items")
def list_items():
    start_time = time.time()
    meter_items_counter.add(1)

    with tracer.start_as_current_span("consult_items") as span:
        delay = random.uniform(0.01, 0.05)  
        time.sleep(delay)
        span.set_attribute("items.total", TOTAL_ITEMS)
        span.set_attribute("items.delay_ms", round(delay * 1000, 2))

    duration = time.time() - start_time
    meter_items_duration.record(duration)

    return {
        "items": ITEMS, 
        "total": TOTAL_ITEMS
    }

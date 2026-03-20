from opentelemetry.sdk.resources import Resource
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry import trace

from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry import metrics


def config_opentelemetery(app, nome_servico: str):
    resource = Resource.create({"service.name": nome_servico})
    set_tracing(resource)
    set_metrics(resource)
    FastAPIInstrumentor.instrument_app(app)
    HTTPXClientInstrumentor().instrument()

def set_tracing(resource):
    "configure the tracing provider with an otlp exporter that sends traces to the collector"
    trace_exporter = OTLPSpanExporter(endpoint="http://otel-collector:4317", insecure=True)
    trace_provider = TracerProvider(resource=resource)
    trace_provider.add_span_processor(BatchSpanProcessor(trace_exporter))
    trace.set_tracer_provider(trace_provider)

def set_metrics(resource):
    "configure the metrics provider with an otlp exporter that sends metrics to the collector"
    metric_exporter = OTLPMetricExporter(endpoint="http://otel-collector:4317", insecure=True)
    metric_reader = PeriodicExportingMetricReader(metric_exporter)
    metric_provider = MeterProvider(resource=resource, metric_readers=[metric_reader])
    metrics.set_meter_provider(metric_provider)

from contextlib import asynccontextmanager

try:
    import elasticapm
except ImportError:
    elasticapm = None


@asynccontextmanager
async def trace_span(name: str, span_type: str = "custom"):
    if elasticapm:
        with elasticapm.capture_span(name, span_type):
            yield
    else:
        yield

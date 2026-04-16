from os import getenv
from typing import Any

import elasticapm

config = {
    "service_name": getenv("APM_SERVICE_NAME"),
    "server_url": getenv("APM_SERVER_URL"),
    "environment": getenv("APM_ENVIRONMENT"),
    "flush_interval": "0s",
}

apm = elasticapm.Client(**config)

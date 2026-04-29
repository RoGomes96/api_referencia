from os import getenv

import elasticapm

from api_referencia.services.apm.apm_client import APMElastic


def create_apm_client() -> elasticapm.Client:
    server_url = getenv("APM_SERVER_URL")
    if not server_url:
        return None

    config = {
        "service_name": getenv("APM_SERVICE_NAME", ""),
        "server_url": getenv("APM_SERVER_URL", ""),
        "environment": getenv("APM_ENVIRONMENT", ""),
        "flush_interval": "0s",
    }

    return elasticapm.Client(**config)


# Instância singleton para uso em decorators e models
apm_client = create_apm_client()
apm_service = APMElastic(apm_client) if apm_client else None

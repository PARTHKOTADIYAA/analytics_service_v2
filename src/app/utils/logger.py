from aws_lambda_powertools import Logger

logger = Logger(service="analytics-service")


def log_smart_event(event: dict):
    """
    Logs the incoming Lambda event without dumping sensitive headers.
    Matches the pattern used across other services.
    """
    try:
        method = event.get("httpMethod", "UNKNOWN")
        path = event.get("path", "UNKNOWN")
        source_ip = (
            event.get("requestContext", {})
            .get("identity", {})
            .get("sourceIp", "UNKNOWN")
        )
        logger.debug(
            "Incoming request",
            extra={
                "method": method,
                "path": path,
                "source_ip": source_ip,
            },
        )
    except Exception:
        logger.debug("Could not parse event for smart logging")

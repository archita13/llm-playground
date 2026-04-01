# tools.py part-1: read-only tools since they are safe. No confirmation needed to run these. 
# Here I define what each tool does.

from datetime import datetime, timedelta
import random

def get_metrics(service: str, window_minutes: int=5) -> dict:
    """
    Get current metrics for a given service and metric name. 
    In a real implementation, this would query a monitoring system like CloudWatch or Datadog.
    """
    # Mocked data - 
    mock_data = {
        "payments_api":{
            "error_rate": 0.7, #CRITICAL - above 0.5
            "p99_latemcy_ms": 1000, # HIGH - above 800ms
            "cpu_usage_percent": 40, # HIGH - above 50%
        },
        "orders_api":{
            "error_rate": 0.2, # LOW - below 0.5
            "p99_latemcy_ms": 500, # MEDIUM - above 300ms
            "cpu_usage_percent": 20, # LOW - less than 30%
        },
    }
    data = mock_data.get(service, {"error": f"Unknown service: {service}"})
    return {"service": service, "window_minutes": window_minutes, **data}

def get_recent_deploys(service: str, limit: int=5) -> dict:
    """
    Get recent deployment history for a service.
    """
    now = datetime.now()
    mock_deploys={
        "payments_api":[
            {"version": "v2.3.1", "deployed_at": (now - timedelta(minutes=15)).isoformat(),
             "deployed_by": "sahu", "status": "active"},
            {"version": "v2.3.0", "deployed_at": (now - timedelta(days=1)).isoformat(),
             "deployed_by": "archita", "status": "inactive"},
        ],
        "orders_api":[
            {"version": "v1.5.0", "deployed_at": (now - timedelta(days=2)).isoformat(),
             "deployed_by": "system", "status": "active"},
            {"version": "v1.4.5", "deployed_at": (now - timedelta(days=10)).isoformat(),
             "deployed_by": "ci-pipeline", "status": "inactive"},
        ],
    }
    deploys = mock_deploys.get(service,[])
    return{"service":service,"deploys":deploys[:limit]}
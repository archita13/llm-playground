# These are what the model reads. Description quality = agent quality

TOOL_SCHEMAS = [
    {
        "name": "get_metrics",
        "description": (
            "Get real-time health metrics for a service: error rate, p99 latency and CPU usage."
            " Call this first when investigating any service issues. Thresholds: error_rate > 0.5 is critical,"
            "> 0.2 is medium. p99 latency > 800ms is high, > 300ms is medium. CPU usage > 80% is critical, > 50% is high."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "service": {
                    "type": "string",
                      "description": "Name of the service to query metrics for.  e.g. 'payments-api', 'orders-api'."
                      },
                "window_minutes": {
                    "type": "integer", 
                    "description": "Time window in minutes to look back for metrics.", 
                    "default": 5
                    }
            },
            "required": ["service"]
        }
    },

     {
        "name": "get_recent_deploys",
        "description": (
           "Get recent deployment history for a service. Call this when metrics "
            "are degraded to check if a recent deploy correlates with the issue. "
            "A deployment within the last 30 minutes that coincides with degraded "
            "metrics is a strong rollback signal."
        ),  
        "input_schema":{
            "type": "object",
            "properties": {
                "service": {"type": "string"},
                "limit": {
                    "type": "integer",
                    "description": "Number of recent deploys to return. Default 5.",
                    "default": 5
                }
            },
            "required": ["service"]
        }

    }
]
# This is he heart of the agent - the loop that runs till the model says it's done

# Part 1 - system prompt
SYSTEM_PROMPT = """
You are a senior software engineer working at operations for your company.
Your job: investigate service and generate a detailed incident report highlighting the root cause 
and give remediateion steps. You have access to tools to query real-time metrics and recent deploy history for the service.
Use these tools to gather data and analyze the incident.

## Investigation Process
Always follow this order
1. Check metrics for the reported service
2. If metrics are degraded, check recent deploys to see if a recent deploy correlates with the issue.
3. Based on the data, analyze the root cause, severity and remediation steps.

## Decision rules
1. error_rate > 0.5 and recent_deploy < 60mins means that the incidince has been introduced due to a buggy deployment.
2. If p99_latemcy_ms>500ms and cpu_usage_percent > 50%, then service is either receiving high traffic or 
has an inefficient code path. If there is no recent deploy, then it's likely a traffic surge. If there is a recent deploy, 
then it's likely an inefficient code path introduced in the deploy. If it is traffic surge, then the fix is to scale up. 
If it's an inefficient code path, then the fix is to rollback.
3. If multiple services are degraded, then it's likely an infra issue. 
Look for commonalities in the degraded metrics across services to identify the root cause.

### Actions
1. Be decisive — don't ask for permission to check metrics or deploy history. Just do it.
2. Run parallel tool calls when investigating independent services

## Output format
Generate a structure deep-dive and remediation response, along with incidence summary.
1. Why did this happen? 1 sentence
2. What is the severity? low|medium|high|critical
3. Actions taken. 2,3 bullet points describing the steps you took for deep dive.
4. What is the suggested fix? 2 sentences. Be descriptive.
5. Recommended next steps. Mention ETA to fix in minutes.
""".strip()


# Part 2 - dispatching tool calls to real functions.

import json
from tools import get_metrics, get_recent_deploys

TOOL_REGISTRY = {
    "get_metrics": get_metrics,
    "get_recent_deploys": get_recent_deploys,
}

def execute_tool(tool_name: str, tool_input: dict) -> str:
    """
    Execute a tool call from the LLM and return the result as a JSON string.
    Wrap errors so the model can reason about failures.
    """

    fn = TOOL_REGISTRY.get(tool_name)
    if fn is None:
        return json.dumps({"error": f"Unknown tool: {tool_name}"})
    try:
        result = fn(**tool_input)
        return json.dumps(result, indent=2, default=str)
    except TypeError as e:
        # Missing or wrong arguments — model made a schema error
        return json.dumps({"error": f"Invalid arguments: {e}"})
    except Exception as e:
         # Tool itself failed (API down, network error, etc.)
        return json.dumps({"error": f"Tool execution failed: {e}"})
    

# Part 3 - the main loop
# check main.py
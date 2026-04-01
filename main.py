import json
import asyncio
import anthropic
from anthropic.types import MessageParam, TextBlock
from dotenv import load_dotenv

from agent import SYSTEM_PROMPT, execute_tool
from tool_schemas import TOOL_SCHEMAS

load_dotenv()

# Part 3 - the main agentic loop

client = anthropic.AsyncAnthropic()

class AgentResult:
    def __init__(self, final_response: str, steps: int, tool_calls: list[str]):
        self.final_response = final_response
        self.steps = steps
        self.tool_calls = tool_calls

async def run_agent(user_message: str, max_iterations: int = 3) -> AgentResult:
    """
    Run the operations agent until it reaches a conclusion or hits the iteration limit.
    return the final response and the log of what happened.
    """
    messages: list[MessageParam] = [{"role": "user", "content": user_message}]
    iteration = 0
    tool_calls_made = []

    print(f"\nArchita's operation agent is starting: '{user_message}'")
    print("&" * 60)

    while iteration < max_iterations:
        iteration += 1

        # Call the model
        response = await client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=600,
            system=SYSTEM_PROMPT,
            tools=TOOL_SCHEMAS,
            messages=messages,
        )

        # Add the model's response to history
        messages.append({"role": "assistant", "content": response.content})

        # --- TERMINAL CONDITION ---
        if response.stop_reason == "end_turn":
            # Model is done — extract the text response
            final_text = next(
                (b.text for b in response.content if isinstance(b, TextBlock)),
                "No text response generated."
            )
            print(f"\n{'&'*60}")
            print("Agent complete.")
            return AgentResult(final_text, iteration, tool_calls_made)
        
        # --- TOOL USE CONDITION ---
        if response.stop_reason == "tool_use":
            tool_blocks = [b for b in response.content if b.type == "tool_use"]
            tool_results = []

            for block in tool_blocks:
                print(f"\n[Step {iteration}] Calling: {block.name}")
                print(f"  Input: {json.dumps(block.input, indent=4)}")

                result_str = execute_tool(block.name, block.input)
                result_data = json.loads(result_str)

                print(f"  Result: {json.dumps(result_data, indent=4)[:300]}...")

                tool_calls_made.append(block.name)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result_str,
                })
                
            # Return all tool results to the model in one message
            messages.append({"role": "user", "content": tool_results})
            continue

        # Unexpected stop reason
        print(f"Unexpected stop_reason: {response.stop_reason}")
        break

    return AgentResult("Max iterations reached.", iteration, tool_calls_made)

# Part 4: run it

def main():
    # Run the operations agent with a sample incident
    result = asyncio.run(run_agent("Investigate the payments_api & orders_api services because we are getting large number of customer complaints about" \
    " failed transactions in the last 15 minutes. Please create separate reports for all the services."))

    print("\n" + "&"*60)
    print("INCIDENT REPORT")
    print("&"*60)
    print(result.final_response)
    print("\n" + "-"*60)
    print(f"Steps taken: {result.steps}")
    print(f"Tools called: {result.tool_calls}")

if __name__ == "__main__":
    main()

# Expected output (abbreviated):
# Agent starting: 'Investigate the payments-api...'
# ============================================================
# [Step 1] Calling: get_metrics
#   Input: {"service": "payments-api", "window_minutes": 5}
#   Result: {"error_rate_pct": 8.7, "p99_latency_ms": 1840...
#
# [Step 2] Calling: get_recent_deploys
#   Input: {"service": "payments-api"}
#   Result: {"deploys": [{"version": "v2.3.1", "deployed_at"...
#
# [Step 3] Calling: query_logs       ← parallel with step 2
#   Input: {"service": "payments-api", "severity": "ERROR"}
#   Result: {"logs": [{"msg": "N+1 query detected: 847 SELECT...
#
# [Step 4] Calling: check_dependencies
#   Input: {"service": "payments-api"}
#   Result: {"dependencies": [{"name": "postgres-primary", "status": "degraded"...
#
# [Step 5] Calling: trigger_rollback  ← only if conditions met
# [Step 6] Calling: page_oncall
# [Step 7] Calling: create_incident
#
# ============================================================
# INCIDENT REPORT
# Root cause: N+1 query pattern introduced in v2.3.1 is overwhelming
# postgres-primary (94% CPU), causing cascading timeouts across
# payments-api and orders-api.
# ...
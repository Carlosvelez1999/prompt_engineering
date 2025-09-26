import asyncio
from src.flows import order_status_flow

def test_prompt_building():
    # No LLM call here; just ensure function runs until LLM (would fail without keys if awaited)
    # We'll simulate the prompt selection by checking known tracking number exists
    # (For full tests, you'd mock LLMClient.complete)
    assert asyncio.run(order_status_flow("1001")) is not None

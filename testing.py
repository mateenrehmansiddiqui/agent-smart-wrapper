import os
from anthropic import Anthropic
from dotenv import load_dotenv
load_dotenv()
 
client = Anthropic()
 
# ---------------------------------------------------------------------------
# STEP 1: Define the actual Python functions first.
# These are real, callable functions — this is the part that was missing
# before. The schema below just describes them to Claude; it doesn't wire
# them up. We wire them up ourselves in the dispatch dict (Step 4).
# ---------------------------------------------------------------------------
def add_numbers(a, b):
    return a + b
 
 
def multiply_numbers(a, b):
    return a * b
 
 
# A dispatch dict: maps the tool NAME (a string Claude sends back) to the
# real function we should call. This is the missing link from before.
tool_functions = {
    "add_numbers": add_numbers,
    "multiply_numbers": multiply_numbers,
}
 
# ---------------------------------------------------------------------------
# STEP 2: Describe both tools to Claude via JSON schema.
# Claude only ever sees this description — never the functions themselves.
# ---------------------------------------------------------------------------
tools = [
    {
        "name": "add_numbers",
        "description": "Add two numbers together and return the sum.",
        "input_schema": {
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "First number"},
                "b": {"type": "number", "description": "Second number"},
            },
            "required": ["a", "b"],
        },
    },
    {
        "name": "multiply_numbers",
        "description": "Multiply two numbers together and return the product.",
        "input_schema": {
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "First number"},
                "b": {"type": "number", "description": "Second number"},
            },
            "required": ["a", "b"],
        },
    },
]
 
# ---------------------------------------------------------------------------
# STEP 3: Send a message. Try changing this to a multiplication question
# (e.g. "What's 12 times 7?") and watch Claude pick the other tool.
# ---------------------------------------------------------------------------
messages = [{"role": "user", "content": "What's 47 times 89?"}]
 
response = client.messages.create(
    model="claude-sonnet-4-5",  # any current model that supports tool use
    max_tokens=1024,
    tools=tools,
    messages=messages,
)
 
print("=" * 60)
print("RAW RESPONSE — look before you touch it")
print("=" * 60)
print("stop_reason:", response.stop_reason)
print("content:", response.content)
print()
 
# ---------------------------------------------------------------------------
# STEP 4: Look up the requested tool NAME in tool_functions and call the
# real function dynamically. No more hardcoding which math operation to do —
# whatever name Claude sends, we look it up and call it.
# ---------------------------------------------------------------------------
if response.stop_reason == "tool_use":
    # Find the tool_use block (there may be text blocks alongside it)
    tool_use_block = None
    for block in response.content:
        if block.type == "tool_use":
            tool_use_block = block
            break
 
    print("Tool name Claude wants to call:", tool_use_block.name)
    print("Arguments Claude extracted:", tool_use_block.input)
    print("Tool call id:", tool_use_block.id)
    print()
 
    # This is the real dispatch: look up the function by name, then call it
    # with the arguments Claude extracted. This works no matter how many
    # tools we add later, without touching this code again.
    function_to_call = tool_functions[tool_use_block.name]
    result = function_to_call(**tool_use_block.input)
 
    # Build the tool_result block by hand, matching the tool_use_id
    tool_result_block = {
        "type": "tool_result",
        "tool_use_id": tool_use_block.id,
        "content": str(result),  # content must be a string (or list of blocks)
    }
 
    # Append Claude's turn (the tool_use) and our new turn (the tool_result)
    # to the running message history — this is how the conversation continues.
    messages.append({"role": "assistant", "content": response.content})
    messages.append({"role": "user", "content": [tool_result_block]})
 
    # Send it back so Claude can turn the raw number into a natural reply
    final_response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        tools=tools,
        messages=messages,
    )
 
    print("=" * 60)
    print("FINAL RESPONSE — after Claude sees the tool_result")
    print("=" * 60)
    print("stop_reason:", final_response.stop_reason)
    print("content:", final_response.content)
else:
    print("Claude didn't ask to use a tool — stop_reason was:", response.stop_reason)

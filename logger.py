# logger.py - file for the logging mechanisms

from datetime import datetime
import os
import json

def create_log_filename():
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join("logs", f"{timestamp_str}.jsonl")

    return filepath

def log_exchange(filepath, user_message, assistant_reply, input_tokens, output_tokens):

    exchange = {
        "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
        "user": user_message,
        "assistant": assistant_reply,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens
    }

    line = json.dumps(exchange)

    with open(filepath, "a") as f:
        f.write(line + "\n")
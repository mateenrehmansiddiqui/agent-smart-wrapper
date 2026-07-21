# conversation.py -- main conversation engine

import anthropic
import os
from dotenv import load_dotenv
load_dotenv()

client = anthropic.Anthropic()

class Conversation:

    def __init__(self, system_prompt, model):
        self.system_prompt = system_prompt
        self.model = model
        self.conversation_history = []
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.max_tokens = 180_000 
        self.is_warning = False
    
    def send_message(self, user_message: str) -> dict:

        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        response = client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=self.system_prompt,
            messages=self.conversation_history
        )

        assistant_reply = response.content[0].text

        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_reply
        })

        self.total_input_tokens += response.usage.input_tokens
        self.total_output_tokens += response.usage.output_tokens

        current_tokens = self.get_token_count()
        
        if current_tokens >= self.max_tokens:
            self.is_warning = True

        return {
            "reply": assistant_reply,
            "token_count": current_tokens,
            "context_warning": self.is_warning,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens
        }

    
    def get_usage_stats(self) -> int:

        return {
            "input": self.total_input_tokens,
            "output": self.total_output_tokens,
            "total": self.total_input_tokens + self.total_output_tokens
        }
    
    def get_token_count(self) -> int:

        tokens = client.messages.count_tokens(
            model=self.model,
            system=self.system_prompt,
            messages=self.conversation_history
        )

        return tokens.input_tokens
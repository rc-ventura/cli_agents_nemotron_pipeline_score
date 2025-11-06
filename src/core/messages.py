from typing import List, Dict


class Messages:
    """Helper class to generate messages for the LLM"""

    def __init__(self, system_message: str = ""):
        self.system_message = None
        self.messages = []
        self.set_system_message(system_message)

    def set_system_message(self, message):
        self.system_message = {
            "role": "system",
            "content": message
        }

    def add_user_message(self, message):
        self.messages.append({
            "role": "user",
            "content": message
        })

    def add_assistant_message(self, message):
        self.messages.append({
            "role": "assistant",
            "content": message
        })

    def add_tool_message(self, message, id):
        self.messages.append({
            "role": "tool",
            "content": str(message),
            "tool_call_id": id
        })

    def to_list(self) -> List[Dict[str, str]]:
        """Convert the messages to a list"""

        return [self.system_message] + self.messages

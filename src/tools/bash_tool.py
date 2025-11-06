from typing import Dict, Any, Callable
from pydantic import BaseModel, Field
from langchain_core.tools import StructuredTool


def bash_tool_schema() -> Dict[str, Any]:
        """
        Schema for the bash tool for LLM tool calling.
        """
        return {
            "type": "function",
            "function": {
                "name": "exec_bash_command",
                "description": "Execute a bash command and return stdout/stderr and the working directory",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "cmd": {
                            "type": "string",
                            "description": "The bash command to execute"
                        }
                    },
                    "required": ["cmd"],
   },
            },
        }


class BashInput(BaseModel):
    cmd: str = Field(..., description="The bash command to execute")


def create_bash_tool(exec_bash_fn: Callable[[str], Dict[str, str]]) -> StructuredTool:
    return StructuredTool.from_function(
        name="exec_bash_command",
        description="Execute a bash command and return stdout/stderr and the working directory.",
        func=exec_bash_fn,
        args_schema=BashInput,
    )
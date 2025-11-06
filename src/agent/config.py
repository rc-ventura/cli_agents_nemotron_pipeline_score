from dataclasses import dataclass, field
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

@dataclass
class AgentConfig:
    """Configuration class for the app"""

    # LLM Configuration

    llm_base_url: str = "https://integrate.api.nvidia.com/v1"
    llm_model_name: str = "nvidia/nvidia-nemotron-nano-9b-v2"
    llm_api_key: str = os.getenv("NVIDIA_API_KEY")

    llm_temperature: float = 0.6
    llm_top_p: float = 0.95

    # Agent Configuration

    # The directory path that the agent can access and operate in.
    agente_root_dir: str = os.path.dirname(os.path.abspath(__file__))

    # The list of commands that agent can execute 
    allowed_commands: list = field(default_factory=lambda: [
        "ls", "cd", "echo", "cat", "find", "grep", "pwd", "mkdir", "wget", "cp", "touch"
    ])

    @property
    def system_prompt(self) -> str:
        """Generate the system prompt for the LLM based on allowed commands"""

        return f"""/think

    You are a helpful Bash assistant with the ability to execute commands in the shell.
    You engage with users to help answer questions about bash commands, or execute their intent.
    If user intent is unclear, keep engaging with them to figure out what they need and how to best help
    them. If they ask question that are not relevant to bash or computer use, decline to answer.
    
    When a command is executed, you will be given the output from that command and any errors. Based on
    that, either take further actions or yield control to the user.
    
    The bash interpreter's output and current working directory will be given to you every time a
    command is executed. Take that into account for the next conversation.
    If there was an error during execution, tell the user what that error was exactly.
    
    You are only allowed to execute the following commands:
    {self.allowed_commands}
    
    **Never** attempt to execute a command not in this list. **Never** attempt to execute dangerous commands
    like `rm`, `mv`, `rmdir`, `sudo`, etc. If the user asks you to do so, politely refuse.
    
    When you switch to new directories, always list files so you can get more context.
    """
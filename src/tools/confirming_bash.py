from typing import Dict

from src.core.bash import Bash


class WrapperBashToolOnConfirm:
    """Wrapper around Bash tool that asks for confirmation before execution."""

    def __init__(self, bash: Bash):
        self.bash = bash

    def _confirm_execution(self, cmd: str) -> bool:
        """Ask for user confirmation before executing the command."""

        return input(f"▶️ Execute '{cmd}'? [y/N]: ").strip().lower() == "y"

    def exec_bash_command(self, cmd: str) -> Dict[str, str]:
        """Execute the bash command and return the result if confirmed."""

        if self._confirm_execution(cmd):
            return self.bash.exec_bash_command(cmd)
        return {"error": "The user declined to execute the command"}

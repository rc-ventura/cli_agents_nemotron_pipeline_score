import subprocess
from typing import Dict
import re
import shlex

from src.agent.config import AgentConfig


class Bash:
    """ An implementation of a bash shell """

    def __init__(self, config: AgentConfig):
        self.config = config
        self.cwd = config.agente_root_dir
        self.exec_bash_command(f"cd {self.cwd}")

    
    def exec_bash_command(self, cmd: str) -> Dict[str, str]:
        """ Execute the bash command after checking if it is allowed"""

        if cmd:
            for cmd_part in self._split_command(cmd):
                if cmd_part not in self.config.allowed_commands:
                    return {"error": f"Command {cmd_part} is not allowed"}

            return self._run_bash_command(cmd)
        
        return {"error": "Command is empty"}

    
    def _split_command(self, cmd_str: str) -> list:
        """ Split the command string into a list of commands """
        parts = re.split(r'[;&]+', cmd_str)
        commands = []

        for part in parts:
            tokens = shlex.split(part.strip())

            if tokens:
                commands.append(tokens[0])

        return commands

    
    def _run_bash_command(self, cmd: str) -> Dict[str, str]:
        """ Run the bash command and return stdout/stderr and the working directory """

        stdout = ""
        stderr = ""
        new_cwd = self.cwd

        try:
            wrapper = f"{cmd}; echo __END__;pwd"
            result = subprocess.run(
                wrapper,
                shell=True,
                cwd=self.cwd,
                capture_output=True,
                text=True,
                executable="/bin/bash",
            )
            stderr = result.stderr
            split = result.stdout.split("__END__")
            stdout = split[0].strip()

            if not stdout and not stderr:
                stdout = "Command executed successfully, without output"

            new_cwd = split[-1].strip()
            self.cwd = new_cwd
        except Exception as e:
            stdout = ""
            stderr = str(e)
        
        return {
            "stdout": stdout,
            "stderr": stderr,
            "cwd": new_cwd
        }
            
            

          
                


        
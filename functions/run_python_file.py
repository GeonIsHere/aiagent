import os
import subprocess
from openai.types.chat import ChatCompletionToolParam

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
        try:
            working_dir_abs = os.path.abspath(working_directory)
            target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))

            valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
            if not valid_target_file:
                return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
            if not os.path.isfile(target_file):
                return f'Error: "{file_path}" does not exist or is not a regular file'
            if not target_file.endswith('.py'):
                return f'Error: "{file_path}" is not a Python file'

            command = ["python", target_file]
            if args:
                command.extend(args)

            process = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30)

            outputstring = ""
            if process.returncode != 0:
                outputstring += f"Process exited with code {process.returncode}\n"
            if not process.stdout and not process.stderr:
                outputstring += "No output produced\n"
            else:
                if process.stdout:
                    outputstring += f"STDOUT: {process.stdout}\n"
                if process.stderr:
                    outputstring += f"STDERR: {process.stderr}"
            return outputstring
                   
        except Exception as e:
            return f"Error: executing Python file: {e}"

schema_run_python_file: ChatCompletionToolParam = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes the specified python file relative to the working directory. Returns a string with STDOUT and/or STDERR, 'No output produced', or returncode",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "items": {"type": "string"},
                    "description": "File path to execute the file's code, relative to the working directory (default is the working directory itself)",
                },
                "args": {
                    "type": "array",
                    "item": "string",
                    "description": "Additional optional arguments to be included when executing the file",
                },
            },
            "required": ["file_path"],
        },
    },
}
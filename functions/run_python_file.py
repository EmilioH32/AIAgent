import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file whose path is relative to working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path to file, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items= types.Schema(
                    type=types.Type.STRING,
                    description="Arguments passed to the run_python_file function"
                ),
                description="List of arguments of type string passed to the run_python_file function"
            )
        },
        required=["file_path"],
    ),
)

def run_python_file(working_directory, file_path, args=None):
    working_dir_abs = os.path.abspath(working_directory)
    target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
    is_valid_path = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

    if not is_valid_path:
        return f"Error: Cannot execute \"{file_path}\" as it is outside the permitted working directory"

    if not os.path.isfile(target_file_path):
        return f"Error: \"{file_path}\" does not exist or is not a regular file"
    
    if target_file_path[-3:] != ".py":
        return f"Error: \"{file_path}\" is not a Python file"
    
    command = ["python", target_file_path]
    
    if args:
        command.extend(args)

    try:
        completed_process = subprocess.run(command,
                                            cwd=working_dir_abs,
                                            capture_output=True,
                                            text=True,
                                            timeout=30)
        
        res = ""
        if completed_process.returncode != 0:
            res += f"Process exited with code {completed_process.returncode}"
        if completed_process.stdout and completed_process.stderr:
            res += "No output produced"
        else:
            res += f"STDOUT: {completed_process.stdout}"
            res += f"STDERR: {completed_process.stderr}"

        return res

    except Exception as e:
        return f"Error: executing Python file: {e}"
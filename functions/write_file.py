import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a file path relative to working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path to file, relative to the working directory (default is the working directory itself)",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="String content to be written to a file"
            )
        },
        required=["file_path", "content"],
    ),
)

def write_file(working_directory, file_path, content):
    working_dir_abs = os.path.abspath(working_directory)
    target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
    is_valid_path = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

    if not is_valid_path:
        return f"Error: Cannot write to \"{file_path}\" as it is outside the permitted working directory"

    if os.path.isdir(target_file_path):
        return f"Error: Cannot write to \"{file_path}\" as it is a directory"
    
    try:
        parent = os.path.dirname(target_file_path)
        os.makedirs(parent, exist_ok=True)

        with open(target_file_path, "w") as f:
            f.write(content)

        return f"Successfully wrote to \"{file_path}\" ({len(content)} characters written)"

    except Exception as e:
        return f"Error: {e}"
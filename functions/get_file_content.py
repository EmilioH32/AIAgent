from config import MAX_CHARS
import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Prints file content in a specified directory relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path (relative to working directory), to read contents from"
            ),
        },
        required=["file_path"],
    ),
)

def get_file_content(working_directory, file_path):
    working_dir_abs = os.path.abspath(working_directory)
    target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
    valid_target_file_path = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs
    
    if not valid_target_file_path:
        return f"Error: Cannot read \"{file_path}\" as it is outside the permitted working directory"
    
    if not os.path.isfile(target_file_path):
        return f"Error: File not found or is not a regular file: \"{file_path}\""

    try:
        with open(target_file_path, "r") as f:
            file_content_str = f.read(MAX_CHARS)
            if f.read(1):
                file_content_str += f"[... File \"{file_path}\" truncated at {MAX_CHARS} characters]"
    
        return file_content_str
    except Exception as e:
        return f"Error: {e}"
    
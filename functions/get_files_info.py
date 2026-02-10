import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt


def get_files_info(working_directory, directory="."):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
    
    if os.path.commonpath([working_dir_abs, target_dir]) != working_dir_abs: 
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
    if not os.path.isdir(target_dir): 
        return f'Error: "{directory}" is not a directory'
    
    files_info = []
    for filename in os.listdir(target_dir):
        filepath = os.path.join(target_dir, filename)
        file_size = os.path.getsize(filepath)
        isdir = os.path.isdir(filepath)
        files_info.append(
            f"- {filename}: file_size={file_size}, is_dir={isdir}"
        )    

    return "\n".join(files_info)

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)


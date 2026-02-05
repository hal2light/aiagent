import os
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


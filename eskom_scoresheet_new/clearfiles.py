import os
import shutil
import stat

# Path to the main input directory
input_directory = r"C:\Users\Shraddha\Downloads\eskom_scoresheet_newpedits\eskom_scoresheet_new\input"

# Sub-folders to delete inside each folder
subfolders_to_delete = ["processed", "errors", "logs"]

def remove_readonly(func, path, excinfo):
    """Clear the readonly bit and reattempt the removal"""
    os.chmod(path, stat.S_IWRITE)
    func(path)

# Iterate through items in the input directory
for folder_name in os.listdir(input_directory):
    folder_path = os.path.join(input_directory, folder_name)

    # Check if it is a directory
    if os.path.isdir(folder_path):
        for subfolder in subfolders_to_delete:
            target_path = os.path.join(folder_path, subfolder)

            # Check if the target subfolder exists before attempting to delete
            if os.path.exists(target_path) and os.path.isdir(target_path):
                try:
                    # onerror handles read-only files/folders in Windows
                    shutil.rmtree(target_path, onerror=remove_readonly)
                    print(f"Successfully deleted: {target_path}")
                except Exception as e:
                    print(f"Error deleting {target_path}: {e}")

print("Cleanup process completed.")
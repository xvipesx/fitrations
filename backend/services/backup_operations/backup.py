import os

from services.backup_operations import archive

def backup_result(file):
    zip_path = archive.compress(file)
    filename = os.path.basename(zip_path)
    return zip_path, filename


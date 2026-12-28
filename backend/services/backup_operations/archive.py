import os
import zipfile

from utils import datetime_helpers
from db.connection import BACKUP_DIR

def compress(file):
    timestamp = datetime_helpers.file_timestamp()
    filename = f"FitRationsDB_{timestamp}.zip"
    archive_path = os.path.join(BACKUP_DIR, filename)
    os.makedirs(BACKUP_DIR, exist_ok=True)
    with zipfile.ZipFile(archive_path, mode='x') as zip_file:
        zip_file.write(file)
    return archive_path

def verify_zip(file):
    result = zipfile.is_zipfile(file)
    return result

def inspect(file):
    errors = []
    with zipfile.ZipFile(file) as zf:
        for info in zf.infolist():
            if len(zf.infolist()) == 1 and info.filename == 'fitrations.db':
                continue
            elif len(zf.infolist()) > 1:
                status = f"{len(zf.infolist())} files found in the zip file which is greater than the 1 file expected."
                errors.append(status)
            elif info.filename != 'fitrations.db':
                status = f"The file contained in the zip archive does not match a FitRation database name."
                errors.append(status)
    if len(errors) < 1:
        print("Backup database successfully inspected for appropriate contents.")
        return True
    else:
        print(f"The following issues were found with the backup database: {errors}")
        return False

def extract(dir, file):
    print("Extracting file...")
    with zipfile.ZipFile(file, "r") as zf:
        zf.extractall(dir)
        return True
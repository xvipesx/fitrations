import os
import uuid
import zipfile
import tempfile
import shutil

from db.connection import BACKUP_DIR

def extract(file):
    with zipfile.ZipFile(file, "r") as zf:
        zf.extractall()
        os.remove(file)

# Restore process entry point is here. 
def restore_result(file):
    temp_dir = tempfile.mkdtemp(dir=BACKUP_DIR)
    restore_path = os.path.join(temp_dir, f"{uuid.uuid4()}.zip")
    try:
        # 1. Write the upload to a tmp directory on the volume
        with open(restore_path, "wb") as dst:
            shutil.copyfileobj(file.file, dst)
        print(f"Upload written to: {restore_path}")
        # 2. Extract the zip
        # 3. Validate the extract .db file
        # 4. Swap the validated .db file into the DB_PATH
        # 5. Knock out a quick verification post-swap that it all worked. 
    except Exception as error:
        raise RuntimeError(f"Failed to write uploaded backup to {restore_path}") from error
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

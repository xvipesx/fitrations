import os
import uuid
import tempfile
import shutil

from db.connection import BACKUP_DIR, DB_PATH
from services.backup_operations.archive import inspect, verify_zip, extract
from services.backup_operations.validation import verify_schema


def restore_result(file):
    temp_dir = tempfile.mkdtemp(dir=BACKUP_DIR)
    temp_name = f"{uuid.uuid4()}.zip"
    restore_path = os.path.join(temp_dir, temp_name)
    unverified_db = os.path.join(temp_dir, "fitrations.db")

    try:
        print("Beginnning restoration of backup...")
        # 1. Write the upload to a tmp directory on the volume
        try:
            with open(restore_path, "wb") as dst:
                shutil.copyfileobj(file.file, dst)
            print(f"Upload written to: {restore_path}")
        except Exception as error:
            raise RuntimeError(f"Failed to write uploaded backup to {restore_path}") from error
        # 2. Validate the file is a valid zip file
        try:
            result = verify_zip(restore_path)
            if result is True:
                print("Zip archive verified.")
        except Exception as error:
            raise RuntimeError("Uploaded is not a valid zip file. Please upload an appropriate archive.")
        # 3. Validate the file contains just the db file
        try:
            if inspect(restore_path) is True:
                pass
        except Exception as error:
            raise FileNotFoundError("No FitRations db file found in the archive.")
        # 4. Extract the db file
        try:
            if extract(temp_dir, restore_path) is True:
                pass
        except Exception as error:
            raise Exception("Failed to extract the archive. Please try again.")
        # 5. Validate the extracted .db file
        try:
            if verify_schema(unverified_db) is True:
                verified_db = unverified_db
                pass
            else:
                raise Exception("Backup database failed schema verification.")
        # 6. Swap the validated .db file into the DB_PATH
        except:
            raise Exception("Unable to verify database schema.")
        try:
            os.rename(verified_db, DB_PATH)
            print(f"Backup database file copied to: {DB_PATH}")
        except Exception as error:
            raise RuntimeError(f"Failed to overwrite old database with backup database at {DB_PATH}") from error
        # 7. Knock out a quick verification post-swap that it all worked. 
    except:
        raise Exception("Database restore failed.")
    finally:
       shutil.rmtree(temp_dir, ignore_errors=True)

import zipfile
import os
import uuid
import sqlite3

from utils import datetime_helpers
from db.connection import BACKUP_DIR

# Set SQLite Header byte identification for future DB verification
HEADER = "53 51 4C 69 74 65 20 66 6F 72 6D 61 74 20 33 00"

class BackupFile:
    def __init__(self, file):
        self.target = file

    def compress(self):
        timestamp = datetime_helpers.file_timestamp()
        filename = f"FitRationsDB_{timestamp}.zip"
        archive_path = os.path.join(BACKUP_DIR, filename)
        os.makedirs(BACKUP_DIR, exist_ok=True)
        with zipfile.ZipFile(archive_path, mode='x') as zip_file:
            zip_file.write(self.target)
        return archive_path

    def verify_zip(self):
        result = zipfile.is_zipfile(self.target)
        return result

    def rename(self):
        new_name = f"{uuid.uuid4()}.zip" # Assign a random UUID server-side to uploaded file
        return new_name

    def inspect(self):
        errors = []
        with zipfile.ZipFile(self.target) as zf:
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

    def extract(self):
        with zipfile.ZipFile(self.target, "r") as zf:
            zf.extractall()
            os.remove(self.target)

    def verify_schema(self):
        # Set expected column names for each table
        database_columns = {"FOOD_UUID", "NAME", "CALORIES", "PROTEIN", "CARBS", "FAT", "SERVING_SIZE"}
        journal_columns = {"JOURNAL_UUID", "FOOD_UUID", "MEAL_TYPE", "PORTION", "DATE"}
        goal_columns = {"CALORIES", "PROTEIN", "CARBS", "FAT"}
        # Set expected table names
        tables = {
            "Food_Database": database_columns,
            "Food_Journal": journal_columns,
            "Goals": goal_columns 
            }

        print("Verifying the backup file's schema...")

        try: 
            # Establish connection to the passed tmp DB path
            conn = sqlite3.connect(self.target)
            cursor = conn.cursor()
            for table_name, expected_columns in tables.items():
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                existing_columns = {row[1] for row in columns}
                if not expected_columns.issubset(existing_columns):
                    missing = expected_columns - existing_columns
                    unexpected = existing_columns - expected_columns
                    print(f"Schema mismatch detected.")
                    if missing:
                        return f"Missing columns: {missing}"
                    if unexpected:
                        return f"Unexpected columns found: {unexpected}"
                else:
                    print(f"{table_name} schema verified successfully.")
        except sqlite3.Error as error:
            print("The following error occurred -", error)
            return False
        finally:
            cursor.close()
            conn.close()    

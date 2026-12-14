import os
from db.connection import BACKUP_DIR
from services.backup_operations.backup_file import BackupFile

# Verify the backup directory exists and set the incoming file's location to /tmp in that directory
# Then rename the DB file to a server provided name before write
def verify_path(file):
    uploaded_file = BackupFile(file)
    renamed_file = uploaded_file.rename()
    if os.path.exists(BACKUP_DIR):
        # Create temporary directory in /backups
        temp = BACKUP_DIR + '/tmp'
        try:
            os.mkdir(temp)
            restore_path = os.path.join(temp, renamed_file)
            return restore_path # Returns a full path UUID named zip
        except FileExistsError:
            print('Directory already exists.')
    else:
        print("Error - backup directory does not exist.")
        return "Error - backup directory does not exist."

def process_backup(path):
    backup = BackupFile(path)
    return backup.verify_zip()
    # Verify the file is a proper zip file and then check its contents
    status = backup.inspect()
    print(status)
    #if backup.verify_zip() == True:
    #    print("It's a zip file!")
    #else:
    #    print("Something went wrong.")
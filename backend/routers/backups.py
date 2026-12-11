from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
import os

from services.backups.backup_file import BackupFile
from db.connection import DB_PATH, BACKUP_DIR

router = APIRouter()

@router.get('/backup_db')
async def download_db():
    db_file = BackupFile(DB_PATH)
    zip_path = db_file.compress()
    filename = os.path.basename(zip_path)
    return FileResponse(path=zip_path, media_type="application/octet-stream", filename=filename)

@router.post('/restore_db')
async def upload_file(file: UploadFile = File(...)):
    try:
        if os.path.exists(BACKUP_DIR):
            # Tag backup file with restore prefix to identify the specifically uploaded backup file
            filename = "restore_" + file.filename
            restore_path = os.path.join(BACKUP_DIR, filename)
            # Save restore file to backup directory temporarily
            with open(restore_path, "wb") as f:
                f.write(await file.read())
            # Now verify the file as a valid zip
            restore_file = BackupFile(restore_path)
            file_verified = restore_file.verify()
            if file_verified:
                return {"status": f"{filename} saved to disk and verified."}
            else:
                os.remove(restore_path)
                return {"status": "Bad file upload. Try again."}
        else:
            return {"status": "Backup directory not found."}
    except Exception:
        raise HTTPException(500, "Restore failed.")
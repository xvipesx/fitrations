from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
import os

from db.connection import DB_PATH
from services.backup_operations.backup_file import BackupFile
from services.backup_operations import restore

router = APIRouter()

@router.get('/backup_db')
async def backup_db():
    db_file = BackupFile(DB_PATH)
    zip_path = db_file.compress()
    filename = os.path.basename(zip_path)
    return FileResponse(path=zip_path, media_type="application/octet-stream", filename=filename)

@router.post('/restore_db')
async def restore_db(file: UploadFile = File(...)):
    # Rename file and verify save directory
    verified_path = restore.verify_path(file.filename)
    try:
        with open(verified_path, "wb") as f:
            f.write(await file.read())
            # Verify proper zip file, contents, extract and verify schema then restore
    except Exception:
        raise HTTPException(status_code=500, detail="Failed writing file to backup directory. Check your Docker settings. ")
    result = restore.process_backup(verified_path)
    return result
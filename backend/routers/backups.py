from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from db.connection import DB_PATH
from services.backup_operations import restore, backup

router = APIRouter()

@router.get('/backup_db')
def backup_db():
    try:
        zip_path, filename = backup.backup_result(DB_PATH)
        return FileResponse(path=zip_path, media_type="application/octet-stream", filename=filename)
    except Exception:
        raise HTTPException(status_code=500, detail="Failed backing up file. Check your Docker settings. ")
    
@router.post('/restore_db')
def restore_db(file: UploadFile = File(...)):
    try:
        result = restore.restore_result(file)
        return result
    except Exception as error:
        # TODO: log the full error server-side before removing the detail leak
        raise HTTPException(
            status_code=500,
            detail=f"Failed to restore the backup: {error}"
        )
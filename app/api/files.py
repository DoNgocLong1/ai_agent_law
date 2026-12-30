from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.services.sources import file_registry

router = APIRouter()


@router.get("/files/{source_id}")
def download(source_id: str) -> FileResponse:
    path = file_registry().get(source_id)
    if path is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy file")
    return FileResponse(path, filename=path.name)

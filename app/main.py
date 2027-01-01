import io

from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from app.analysis import analyse_image

app = FastAPI(title="Driver Camera Frame Quality API")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/analyse")
async def analyse(file: UploadFile = File(...)) -> dict:
    data = await file.read()
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(status_code=400, detail="File is not a valid image")
    return {"filename": file.filename, **analyse_image(image)}

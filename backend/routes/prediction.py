
from pathlib import Path
from io import BytesIO

import numpy as np
import tensorflow as tf

from PIL import Image, UnidentifiedImageError
from fastapi import APIRouter, UploadFile, File, HTTPException


# Router prefix
router = APIRouter(prefix="/prediction", tags=["Prediction"])


# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_DIR
    / "model_training"
    / "models"
    / "skin_lesion_cnn.keras"
)

DATASET_PATH = (
    PROJECT_DIR
    / "model_training"
    / "dataset"
)

IMG_SIZE = 224


# Check model and dataset paths
if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

if not DATASET_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")


# Load class names in sorted order
class_names = sorted([
    folder.name
    for folder in DATASET_PATH.iterdir()
    if folder.is_dir()
])

if not class_names:
    raise RuntimeError("No classes found in dataset folder.")


# Load trained CNN model only once
model = tf.keras.models.load_model(MODEL_PATH)

print("CNN Model loaded successfully!")
print("Classes:", class_names)


# Test endpoint
@router.get("/test")
def test_prediction():

    return {
        "success": True,
        "message": "Prediction API is working!"
    }


# Image prediction endpoint
@router.post("/predict")
async def predict_skin_lesion(file: UploadFile = File(...)):

    # Validate file type
    if file.content_type not in ["image/jpeg", "image/png", "image/jpg"]:
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPG or PNG image."
        )

    try:
        # Read uploaded image
        image_bytes = await file.read()

        # Open image
        image = Image.open(BytesIO(image_bytes)).convert("RGB")

        # Resize image
        image = image.resize((IMG_SIZE, IMG_SIZE))

        # Convert image into numpy array
        image_array = np.array(image, dtype=np.float32)

        # Normalize pixel values
        image_array = image_array / 255.0

        # Add batch dimension
        image_array = np.expand_dims(image_array, axis=0)

        # CNN prediction
        predictions = model.predict(
            image_array,
            verbose=0
        )[0]

        # Check model output
        if len(predictions) != len(class_names):
            raise RuntimeError(
                "Model output classes do not match dataset classes."
            )

        # Get predicted class
        predicted_index = int(np.argmax(predictions))
        predicted_class = class_names[predicted_index]

        # Get scores for all classes
        scores = {
            class_names[i]: round(
                float(predictions[i]) * 100, 2
            )
            for i in range(len(class_names))
        }

        return {
            "success": True,
            "filename": file.filename,
            "predicted_class": predicted_class,
            "model_score": round(
                float(predictions[predicted_index]) * 100, 2
            ),
            "class_scores": scores
        }

    except UnidentifiedImageError:
        raise HTTPException(
            status_code=400,
            detail="Invalid image file."
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )

    finally:
        await file.close()
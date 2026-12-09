
from pathlib import Path
from io import BytesIO

import numpy as np
import tensorflow as tf

from PIL import Image, UnidentifiedImageError
from fastapi import APIRouter, UploadFile, File, HTTPException


# Router
router = APIRouter(prefix="/prediction", tags=["Prediction"])


# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_DIR
    / "model_training"
    / "models"
    / "CNN_MODEL"
    / "skin_lesion_cnn_augmented.keras"
)
# Validator CNN model
VALIDATOR_MODEL_PATH = (
    PROJECT_DIR
    / "model_training"
    / "models"
    / "VALIDATOR_MODEL"
    / "skin_validator.keras"
)

# Dataset path
DATASET_PATH = (
    PROJECT_DIR
    / "model_training"
    / "dataset"
)

IMG_SIZE = 224


# Check model paths
if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Main CNN model not found: {MODEL_PATH}")

if not VALIDATOR_MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Validator model not found: {VALIDATOR_MODEL_PATH}"
    )

if not DATASET_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")


# Load class names
class_names = sorted([
    folder.name
    for folder in DATASET_PATH.iterdir()
    if folder.is_dir()
])

if not class_names:
    raise RuntimeError("No classes found in dataset folder.")


# Load both models only once
model = tf.keras.models.load_model(MODEL_PATH)

validator_model = tf.keras.models.load_model(
    VALIDATOR_MODEL_PATH
)

print("Main CNN Model loaded successfully!")
print("Validator CNN Model loaded successfully!")
print("Classes:", class_names)


# Test endpoint
@router.get("/test")
def test_prediction():

    return {
        "success": True,
        "message": "Prediction API is working!",
        "main_model": "Loaded",
        "validator_model": "Loaded"
    }


# Image prediction endpoint
@router.post("/predict")
async def predict_skin_lesion(file: UploadFile = File(...)):

    # Validate file type
    if file.content_type not in [
        "image/jpeg",
        "image/png",
        "image/jpg"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPG or PNG image."
        )

    try:
        # Read uploaded image
        image_bytes = await file.read()

        # Open image
        image = Image.open(
            BytesIO(image_bytes)
        ).convert("RGB")

        # Resize image
        image = image.resize((IMG_SIZE, IMG_SIZE))

        # Convert image to numpy array
        image_array = np.array(
            image,
            dtype=np.float32
        )

        # Normalize image
        image_array = image_array / 255.0

        # Add batch dimension
        image_array = np.expand_dims(
            image_array,
            axis=0
        )

        # ==================================
        # STEP 1: VALIDATOR CNN PREDICTION
        # ==================================

        validator_probability = float(
            validator_model.predict(
                image_array,
                verbose=0
            )[0][0]
        )

        validator_probability = float(
            np.clip(validator_probability, 0.0, 1.0)
        )

        # Validator mapping:
        # 0 = Non_Skin
        # 1 = Skin

        if validator_probability < 0.5:

            return {
                "success": False,
                "filename": file.filename,
                "validator_result": "Non-Skin",
                "skin_probability": round(
                    validator_probability * 100, 2
                ),
                "message": (
                    "Uploaded image is not recognized as a "
                    "skin image. Please upload a suitable image."
                )
            }

        # ==================================
        # STEP 2: MAIN CNN PREDICTION
        # ==================================

        predictions = model.predict(
            image_array,
            verbose=0
        )[0]

        # Check output classes
        if len(predictions) != len(class_names):
            raise RuntimeError(
                "Model output classes do not match dataset classes."
            )

        # Get predicted class
        predicted_index = int(
            np.argmax(predictions)
        )

        predicted_class = class_names[predicted_index]

        # Get scores for all classes
        scores = {
            class_names[i]: round(
                float(predictions[i]) * 100, 2
            )
            for i in range(len(class_names))
        }

        # Final response
        return {
            "success": True,
            "filename": file.filename,

            "validator_result": "Skin",

            "skin_probability": round(
                validator_probability * 100, 2
            ),

            "predicted_class": predicted_class,

            "model_score": round(
                float(predictions[predicted_index]) * 100, 2
            ),

            "class_scores": scores,

            "message": (
                "Image passed validation and was processed "
                "by the skin lesion classification model."
            )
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
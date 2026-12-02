
import os
import numpy as np
import tensorflow as tf
from PIL import Image

# 1. Configuration
IMG_SIZE = 224

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "../models/skin_lesion_cnn.keras"
)

# Class order must match the training script
DATASET_PATH = os.path.join(BASE_DIR, "../dataset")

class_names = sorted([
    folder for folder in os.listdir(DATASET_PATH)
    if os.path.isdir(os.path.join(DATASET_PATH, folder))
])

# 2. Load trained model
model = tf.keras.models.load_model(MODEL_PATH)

print("Model loaded successfully!")
print("Classes:", class_names)

# 3. Take image path from user
image_path = input("\nEnter image path: ").strip().strip('"')

# 4. Check image
if not os.path.isfile(image_path):
    print("Error: Image file not found!")

else:
    try:
        # 5. Load and preprocess image
        img = Image.open(image_path).convert("RGB")
        img = img.resize((IMG_SIZE, IMG_SIZE))

        img_array = np.array(img, dtype=np.float32) / 255.0

        img_array = np.expand_dims(img_array, axis=0)

        # 6. Make prediction
        predictions = model.predict(img_array, verbose=0)[0]

        predicted_index = np.argmax(predictions)
        predicted_class = class_names[predicted_index]
        confidence = predictions[predicted_index] * 100

        # 7. Display result
        print("\n------ PREDICTION RESULT ------")

        print("Predicted Class:", predicted_class)
        print(f"Model Score: {confidence:.2f}%")

        print("\nClass-wise Scores:")

        for i, class_name in enumerate(class_names):
            print(
                f"{class_name}: {predictions[i] * 100:.2f}%"
            )

        print("\nPrediction Completed!")

    except Exception as e:
        print("Error while processing image:", e)
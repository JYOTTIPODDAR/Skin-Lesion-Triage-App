
import os
import numpy as np
import tensorflow as tf

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.abspath(
    os.path.join(
        BASE_DIR,
        "../../models/VALIDATOR_MODEL/skin_validator.keras"
    )
)

IMG_SIZE = (224, 224)

# Load trained model
model = tf.keras.models.load_model(MODEL_PATH)

# Enter image path
IMAGE_PATH = input("Enter image path: ").strip().strip('"')

# Check image exists
if not os.path.exists(IMAGE_PATH):
    print("Image not found!")
    exit()

# Load and preprocess image
img = tf.keras.utils.load_img(
    IMAGE_PATH,
    target_size=IMG_SIZE,
    color_mode="rgb"
)

img_array = tf.keras.utils.img_to_array(img)
img_array = img_array / 255.0

img_array = np.expand_dims(img_array, axis=0)

# Prediction
probability = model.predict(img_array, verbose=0)[0][0]

print("\n----- VALIDATOR RESULT -----")

print(f"Skin probability: {probability * 100:.2f}%")
print(f"Non-Skin probability: {(1 - probability) * 100:.2f}%")

if probability >= 0.5:
    print("Prediction: SKIN")
else:
    print("Prediction: NON-SKIN")
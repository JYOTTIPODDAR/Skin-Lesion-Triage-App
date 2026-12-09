
import os
import numpy as np
from PIL import Image

# Dataset path
dataset_path = "../dataset"

# Image dimensions
IMG_SIZE = 224

# Store images and labels
X = []
y = []

# Class names
class_names = sorted([
    folder for folder in os.listdir(dataset_path)
    if os.path.isdir(os.path.join(dataset_path, folder))
])

print("Classes:", class_names)

# Load and preprocess images
for label, class_name in enumerate(class_names):

    class_path = os.path.join(dataset_path, class_name)

    for image_name in os.listdir(class_path):

        image_path = os.path.join(class_path, image_name)

        try:
            # Open image
            img = Image.open(image_path)

            # Convert to RGB
            img = img.convert("RGB")

            # Resize image
            img = img.resize((IMG_SIZE, IMG_SIZE))

            # Convert to NumPy array
            img_array = np.array(img)

            # Normalize pixel values
            img_array = img_array / 255.0

            X.append(img_array)
            y.append(label)

        except Exception as e:
            print("Error:", image_path, e)

# Convert lists into NumPy arrays
X = np.array(X, dtype=np.float32)
y = np.array(y)

print("\nPreprocessing Completed!")
print("Images shape:", X.shape)
print("Labels shape:", y.shape)
print("Pixel range:", X.min(), "to", X.max())
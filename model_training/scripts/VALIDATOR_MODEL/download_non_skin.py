
import os
import numpy as np
from PIL import Image
from tensorflow.keras.datasets import cifar10

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DEST_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset/Non_Skin")
)

os.makedirs(DEST_DIR, exist_ok=True)

# Download CIFAR-10 dataset
(x_train, y_train), (x_test, y_test) = cifar10.load_data()

# CIFAR-10 class names
class_names = [
    "airplane", "automobile", "bird", "cat", "deer",
    "dog", "frog", "horse", "ship", "truck"
]

total_images = 0
images_per_class = 500

for class_id, class_name in enumerate(class_names):

    class_indices = np.where(y_train.flatten() == class_id)[0]

    for i, index in enumerate(class_indices[:images_per_class]):

        image = Image.fromarray(x_train[index])

        filename = f"{class_name}_{i}.jpg"

        image.save(os.path.join(DEST_DIR, filename))

        total_images += 1

print("Non-Skin dataset downloaded successfully!")
print("Total images:", total_images)
print("Saved at:", DEST_DIR)
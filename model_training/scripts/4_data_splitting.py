
import os
from sklearn.model_selection import train_test_split

dataset_path = "../dataset"

image_paths = []
labels = []

# Read dataset
class_names = sorted([
    folder for folder in os.listdir(dataset_path)
    if os.path.isdir(os.path.join(dataset_path, folder))
])

# Collect image paths and labels
for label, class_name in enumerate(class_names):

    class_path = os.path.join(dataset_path, class_name)

    for image_name in os.listdir(class_path):

        if image_name.lower().endswith((".jpg", ".jpeg", ".png")):

            image_path = os.path.join(class_path, image_name)

            image_paths.append(image_path)
            labels.append(label)

# First split: 70% training, 30% temporary
X_train, X_temp, y_train, y_temp = train_test_split(
    image_paths,
    labels,
    test_size=0.30,
    random_state=42,
    stratify=labels
)

# Second split: 15% validation, 15% testing
X_val, X_test, y_val, y_test = train_test_split(
    X_temp,
    y_temp,
    test_size=0.50,
    random_state=42,
    stratify=y_temp
)

print("Total Images:", len(image_paths))
print("Training Images:", len(X_train))
print("Validation Images:", len(X_val))
print("Testing Images:", len(X_test))
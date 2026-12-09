
import os
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix


# Configuration
IMG_SIZE = 224
BATCH_SIZE = 16
SEED = 42

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Dataset Path
DATASET_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../../dataset")
)

# Trained CNN Model Path
MODEL_PATH = os.path.abspath(
    os.path.join(
        BASE_DIR,
        "../../models/CNN_MODEL/skin_lesion_cnn_augmented.keras"
    )
)

# Results Path
RESULTS_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../../results")
)

os.makedirs(RESULTS_PATH, exist_ok=True)

# 1. Load class names
class_names = sorted([
    folder for folder in os.listdir(DATASET_PATH)
    if os.path.isdir(os.path.join(DATASET_PATH, folder))
])

# 2. Collect image paths and labels
image_paths = []
labels = []

for label, class_name in enumerate(class_names):
    class_path = os.path.join(DATASET_PATH, class_name)

    for image_name in os.listdir(class_path):
        if image_name.lower().endswith((".jpg", ".jpeg", ".png")):
            image_paths.append(os.path.join(class_path, image_name))
            labels.append(label)

# 3. Recreate the same split
X_train, X_temp, y_train, y_temp = train_test_split(
    image_paths, labels,
    test_size=0.30,
    random_state=SEED,
    stratify=labels
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp,
    test_size=0.50,
    random_state=SEED,
    stratify=y_temp
)

# 4. Preprocess test images
def preprocess_image(path, label):
    image = tf.io.read_file(path)
    image = tf.io.decode_image(
        image, channels=3, expand_animations=False
    )
    image = tf.image.resize(image, [IMG_SIZE, IMG_SIZE])
    image = tf.cast(image, tf.float32) / 255.0
    image.set_shape([IMG_SIZE, IMG_SIZE, 3])
    return image, label

test_ds = tf.data.Dataset.from_tensor_slices((X_test, y_test))
test_ds = test_ds.map(preprocess_image)
test_ds = test_ds.batch(BATCH_SIZE).prefetch(tf.data.AUTOTUNE)

# 5. Load trained model
model = tf.keras.models.load_model(MODEL_PATH)

# 6. Evaluate model
test_loss, test_accuracy = model.evaluate(test_ds)

print("\nTest Loss:", test_loss)
print("Test Accuracy:", test_accuracy * 100, "%")

# 7. Predictions
predictions = model.predict(test_ds)
y_pred = np.argmax(predictions, axis=1)

# 8. Classification Report
print("\nClassification Report:\n")
print(classification_report(
    y_test, y_pred,
    labels=list(range(len(class_names))),
    target_names=class_names,
    zero_division=0
))

# 9. Confusion Matrix
cm = confusion_matrix(
    y_test, y_pred,
    labels=list(range(len(class_names)))
)

plt.figure(figsize=(10, 8))
sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=class_names,
    yticklabels=class_names
)

plt.xlabel("Predicted Label")
plt.ylabel("Actual Label")
plt.title("Skin Lesion CNN - Confusion Matrix")
plt.tight_layout()

plt.savefig(
    os.path.join(RESULTS_PATH, "confusion_matrix.png")
)
plt.show()

print("\nEvaluation Completed!")
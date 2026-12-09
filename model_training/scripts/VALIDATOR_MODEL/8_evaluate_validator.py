
import os
import tensorflow as tf
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset_split")
)

MODEL_PATH = os.path.abspath(
    os.path.join(
        BASE_DIR,
        "../../models/VALIDATOR_MODEL/skin_validator.keras"
    )
)

# Settings
IMG_SIZE = (224, 224)
BATCH_SIZE = 16
CLASS_NAMES = ["Non_Skin", "Skin"]

# Load test dataset
test_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(DATASET_PATH, "test"),
    class_names=CLASS_NAMES,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary",
    shuffle=False
)

# Normalize images
def normalize(image, label):
    image = tf.cast(image, tf.float32) / 255.0
    return image, label

test_ds = test_ds.map(normalize)

# Load trained model
model = tf.keras.models.load_model(MODEL_PATH)

# Evaluate model
results = model.evaluate(test_ds, return_dict=True)

print("\nTEST RESULTS")
for metric, value in results.items():
    print(f"{metric}: {value:.4f}")

# Predictions
y_true = np.concatenate([
    labels.numpy().ravel() for images, labels in test_ds
])

y_prob = model.predict(test_ds, verbose=1).ravel()

y_pred = (y_prob >= 0.5).astype(int)

print("\nCLASSIFICATION REPORT")
print(classification_report(
    y_true,
    y_pred,
    labels=[0, 1],
    target_names=CLASS_NAMES,
    zero_division=0
))

print("\nCONFUSION MATRIX")
print(confusion_matrix(y_true, y_pred, labels=[0, 1]))
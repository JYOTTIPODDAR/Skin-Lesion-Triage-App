
import os
import tensorflow as tf
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset_split")
)

MODEL_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "../../models/VALIDATOR_MODEL")
)

os.makedirs(MODEL_DIR, exist_ok=True)

ARCHITECTURE_PATH = os.path.join(
    MODEL_DIR, "validator_architecture.keras"
)

FINAL_MODEL_PATH = os.path.join(
    MODEL_DIR, "skin_validator.keras"
)

# Dataset settings
IMG_SIZE = (224, 224)
BATCH_SIZE = 16

# Load training dataset
train_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(DATASET_PATH, "train"),
    class_names=["Non_Skin", "Skin"],
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary",
    shuffle=True
)

# Load validation dataset
val_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(DATASET_PATH, "validation"),
    class_names=["Non_Skin", "Skin"],
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary",
    shuffle=False
)

# Normalize images
def normalize(image, label):
    image = tf.cast(image, tf.float32) / 255.0
    return image, label

train_ds = train_ds.map(normalize)
val_ds = val_ds.map(normalize)

train_ds = train_ds.prefetch(tf.data.AUTOTUNE)
val_ds = val_ds.prefetch(tf.data.AUTOTUNE)

# Load CNN architecture
model = tf.keras.models.load_model(ARCHITECTURE_PATH)

# Callbacks
early_stop = EarlyStopping(
    monitor="val_loss",
    patience=5,
    restore_best_weights=True
)

checkpoint = ModelCheckpoint(
    FINAL_MODEL_PATH,
    monitor="val_loss",
    save_best_only=True,
    verbose=1
)

# Train model
history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=30,
    callbacks=[early_stop, checkpoint]
)

print("\nTraining completed!")
print("Best model saved at:", FINAL_MODEL_PATH)
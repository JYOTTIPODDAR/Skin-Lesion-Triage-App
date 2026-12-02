
import tensorflow as tf
from tensorflow.keras import layers, models

# 1. Configuration
IMG_SIZE = 224
NUM_CLASSES = 8

# 2. Data Augmentation
data_augmentation = models.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.15),
    layers.RandomZoom(0.10),
    layers.RandomContrast(0.10)
], name="data_augmentation")

# 3. CNN Model Architecture
model = models.Sequential([

    # Input Layer
    layers.Input(shape=(IMG_SIZE, IMG_SIZE, 3)),

    # Data Augmentation
    data_augmentation,

    # First Convolution Block
    layers.Conv2D(32, (3, 3), activation="relu"),
    layers.MaxPooling2D((2, 2)),

    # Second Convolution Block
    layers.Conv2D(64, (3, 3), activation="relu"),
    layers.MaxPooling2D((2, 2)),

    # Third Convolution Block
    layers.Conv2D(128, (3, 3), activation="relu"),
    layers.MaxPooling2D((2, 2)),

    # Flatten Layer
    layers.Flatten(),

    # Fully Connected Layer
    layers.Dense(128, activation="relu"),

    # Dropout
    layers.Dropout(0.5),

    # Output Layer
    layers.Dense(NUM_CLASSES, activation="softmax")
])

# 4. Compile Model
model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

# 5. Display Model Summary
model.summary()
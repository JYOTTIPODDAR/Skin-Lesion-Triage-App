
import os
import tensorflow as tf

from sklearn.model_selection import train_test_split
from tensorflow.keras import layers, models
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint

# 1. Configuration
IMG_SIZE = 224
BATCH_SIZE = 16
EPOCHS = 30
SEED = 42


# 2. Dataset and Model Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Main 8-class CNN dataset
DATASET_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../../dataset")
)

# Main CNN model saving folder
MODEL_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "../../models/CNN_MODEL")
)

os.makedirs(MODEL_DIR, exist_ok=True)

# 3. Collect Image Paths and Labels
class_names = sorted([
    folder for folder in os.listdir(DATASET_PATH)
    if os.path.isdir(os.path.join(DATASET_PATH, folder))
])

image_paths = []
labels = []

for label, class_name in enumerate(class_names):

    class_path = os.path.join(DATASET_PATH, class_name)

    for image_name in os.listdir(class_path):

        if image_name.lower().endswith((".jpg", ".jpeg", ".png")):

            image_paths.append(
                os.path.join(class_path, image_name)
            )

            labels.append(label)

print("Classes:", class_names)
print("Total Images:", len(image_paths))

# 4. Split Dataset
X_train, X_temp, y_train, y_temp = train_test_split(
    image_paths,
    labels,
    test_size=0.30,
    random_state=SEED,
    stratify=labels
)

X_val, X_test, y_val, y_test = train_test_split(
    X_temp,
    y_temp,
    test_size=0.50,
    random_state=SEED,
    stratify=y_temp
)

print("Training Images:", len(X_train))
print("Validation Images:", len(X_val))
print("Testing Images:", len(X_test))

# 5. Image Preprocessing
def preprocess_image(path, label):

    image = tf.io.read_file(path)

    image = tf.io.decode_image(
        image,
        channels=3,
        expand_animations=False
    )

    image = tf.image.resize(
        image,
        [IMG_SIZE, IMG_SIZE]
    )

    image = tf.cast(image, tf.float32) / 255.0

    image.set_shape([IMG_SIZE, IMG_SIZE, 3])

    return image, label


# 6. Create TensorFlow Dataset
AUTOTUNE = tf.data.AUTOTUNE

def create_dataset(paths, labels, training=False):

    dataset = tf.data.Dataset.from_tensor_slices(
        (paths, labels)
    )

    if training:
        dataset = dataset.shuffle(
            buffer_size=len(paths),
            seed=SEED
        )

    dataset = dataset.map(
        preprocess_image,
        num_parallel_calls=AUTOTUNE
    )

    dataset = dataset.batch(BATCH_SIZE)

    dataset = dataset.prefetch(AUTOTUNE)

    return dataset


train_ds = create_dataset(
    X_train,
    y_train,
    training=True
)

val_ds = create_dataset(
    X_val,
    y_val
)

# 7. Data Augmentation
data_augmentation = models.Sequential([

    layers.RandomFlip("horizontal"),

    layers.RandomRotation(0.15),

    layers.RandomZoom(0.10),

    layers.RandomContrast(0.10)

], name="data_augmentation")


# 8. Build CNN Model
model = models.Sequential([

    layers.Input(shape=(IMG_SIZE, IMG_SIZE, 3)),

    # Data Augmentation
    data_augmentation,

    # First Convolution Block
    layers.Conv2D(
        32,
        (3, 3),
        activation="relu"
    ),

    layers.MaxPooling2D((2, 2)),

    # Second Convolution Block
    layers.Conv2D(
        64,
        (3, 3),
        activation="relu"
    ),

    layers.MaxPooling2D((2, 2)),

    # Third Convolution Block
    layers.Conv2D(
        128,
        (3, 3),
        activation="relu"
    ),

    layers.MaxPooling2D((2, 2)),

    # Flatten Layer
    layers.Flatten(),

    # Dense Layer
    layers.Dense(
        128,
        activation="relu"
    ),

    # Dropout
    layers.Dropout(0.5),

    # Output Layer
    layers.Dense(
        len(class_names),
        activation="softmax"
    )

])

# 9. Compile Model
model.compile(

    optimizer="adam",

    loss="sparse_categorical_crossentropy",

    metrics=["accuracy"]

)

model.summary()


# 10. Model Saving Path
model_path = os.path.join(
    MODEL_DIR,
    "skin_lesion_cnn_augmented.keras"
)

# 11. Callbacks
callbacks = [

    EarlyStopping(
        monitor="val_loss",
        patience=5,
        restore_best_weights=True
    ),

    ModelCheckpoint(
        model_path,
        monitor="val_loss",
        save_best_only=True
    )

]

# 12. Train Model
history = model.fit(

    train_ds,

    validation_data=val_ds,

    epochs=EPOCHS,

    callbacks=callbacks

)

# 13. Save Best Model
model.save(model_path)

print("\nTraining Completed!")

print("Model saved at:", model_path)
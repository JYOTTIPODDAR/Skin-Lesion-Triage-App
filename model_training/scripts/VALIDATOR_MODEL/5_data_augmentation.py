
import os
import tensorflow as tf
import matplotlib.pyplot as plt

# 1. Configuration
IMG_SIZE = 224

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset_split")
)

# 2. Data Augmentation Layers
data_augmentation = tf.keras.Sequential([

    tf.keras.layers.RandomFlip("horizontal"),

    tf.keras.layers.RandomRotation(0.10),

    tf.keras.layers.RandomZoom(0.10),

    tf.keras.layers.RandomContrast(0.10)

], name="validator_data_augmentation")


# 3. Load a sample training image
image_path = os.path.join(
    DATASET_PATH,
    "train",
    "Skin"
)

image_names = [
    name for name in os.listdir(image_path)
    if name.lower().endswith((".jpg", ".jpeg", ".png"))
]

if not image_names:
    raise ValueError("No Skin training images found!")

sample_path = os.path.join(image_path, image_names[0])

image = tf.io.read_file(sample_path)

image = tf.io.decode_image(
    image,
    channels=3,
    expand_animations=False
)

image = tf.image.resize(image, [IMG_SIZE, IMG_SIZE])

image = tf.cast(image, tf.float32) / 255.0

image = tf.expand_dims(image, axis=0)


# 4. Generate Augmented Images
plt.figure(figsize=(12, 5))

# Original image
plt.subplot(1, 5, 1)
plt.imshow(image[0].numpy())
plt.title("Original")
plt.axis("off")

# Augmented images
for i in range(4):

    augmented_image = data_augmentation(
        image,
        training=True
    )

    plt.subplot(1, 5, i + 2)
    plt.imshow(augmented_image[0].numpy())
    plt.title(f"Augmented {i + 1}")
    plt.axis("off")

plt.suptitle("Validator Data Augmentation")
plt.tight_layout()
plt.show()

print("Data Augmentation Completed!")
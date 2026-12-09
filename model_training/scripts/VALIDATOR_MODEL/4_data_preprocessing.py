
import os
import tensorflow as tf
import matplotlib.pyplot as plt

# 1. Configuration
IMG_SIZE = 224
BATCH_SIZE = 16

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset_split")
)

CLASSES = ["Non_Skin", "Skin"]

AUTOTUNE = tf.data.AUTOTUNE

# 2. Image Preprocessing Function
def preprocess_image(image_path, label):

    # Read image
    image = tf.io.read_file(image_path)

    # Decode image into RGB
    image = tf.io.decode_image(
        image,
        channels=3,
        expand_animations=False
    )

    # Resize image
    image = tf.image.resize(
        image,
        [IMG_SIZE, IMG_SIZE]
    )

    # Normalize pixel values
    image = tf.cast(image, tf.float32) / 255.0

    image.set_shape([IMG_SIZE, IMG_SIZE, 3])

    return image, label


# 3. Create Dataset Function
def create_dataset(split_name):

    image_paths = []
    labels = []

    for label, class_name in enumerate(CLASSES):

        class_path = os.path.join(
            DATASET_PATH,
            split_name,
            class_name
        )

        for image_name in os.listdir(class_path):

            if image_name.lower().endswith(
                (".jpg", ".jpeg", ".png")
            ):

                image_paths.append(
                    os.path.join(class_path, image_name)
                )

                labels.append(label)

    dataset = tf.data.Dataset.from_tensor_slices(
        (image_paths, labels)
    )

    dataset = dataset.map(
        preprocess_image,
        num_parallel_calls=AUTOTUNE
    )

    dataset = dataset.batch(BATCH_SIZE)
    dataset = dataset.prefetch(AUTOTUNE)

    return dataset


# 4. Create Train, Validation and Test Datasets
train_ds = create_dataset("train")
val_ds = create_dataset("validation")
test_ds = create_dataset("test")

# 5. Check Dataset
for images, labels in train_ds.take(1):

    print("Image Batch Shape:", images.shape)
    print("Label Batch Shape:", labels.shape)

    print("Minimum Pixel Value:", tf.reduce_min(images).numpy())
    print("Maximum Pixel Value:", tf.reduce_max(images).numpy())

    # Display sample image
    plt.imshow(images[0].numpy())
    plt.title("Preprocessed Image")
    plt.axis("off")
    plt.show()

print("\nPreprocessing Completed Successfully!")
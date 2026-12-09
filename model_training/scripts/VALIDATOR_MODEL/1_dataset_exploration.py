
import os
import matplotlib.pyplot as plt
from PIL import Image

# 1. Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset")
)

CLASSES = ["Skin", "Non_Skin"]

VALID_EXTENSIONS = (".jpg", ".jpeg", ".png")

# 2. Dataset Exploration
print("=" * 50)
print("       VALIDATOR DATASET EXPLORATION")
print("=" * 50)

total_images = 0
total_corrupted = 0

for class_name in CLASSES:

    class_path = os.path.join(DATASET_PATH, class_name)

    if not os.path.exists(class_path):
        print(f"\nFolder not found: {class_path}")
        continue

    image_names = [
        name for name in os.listdir(class_path)
        if name.lower().endswith(VALID_EXTENSIONS)
    ]

    valid_images = []
    corrupted_images = []
    dimensions = []

    # 3. Check Images
    for image_name in image_names:

        image_path = os.path.join(class_path, image_name)

        try:
            with Image.open(image_path) as image:
                image.verify()

            # Reopen to read dimensions
            with Image.open(image_path) as image:
                dimensions.append(image.size)

            valid_images.append(image_name)

        except Exception:
            corrupted_images.append(image_name)

    # 4. Display Statistics
    print(f"\nClass: {class_name}")
    print("-" * 30)

    print("Total Images:", len(image_names))
    print("Valid Images:", len(valid_images))
    print("Corrupted Images:", len(corrupted_images))

    total_images += len(valid_images)
    total_corrupted += len(corrupted_images)

    if dimensions:
        print("Sample Image Dimensions:", dimensions[0])

    # 5. Visualize Sample Images
    sample_images = valid_images[:5]

    if sample_images:

        plt.figure(figsize=(12, 4))

        for i, image_name in enumerate(sample_images):

            image_path = os.path.join(
                class_path, image_name
            )

            image = Image.open(image_path).convert("RGB")

            plt.subplot(1, 5, i + 1)
            plt.imshow(image)
            plt.title(class_name)
            plt.axis("off")

        plt.suptitle(f"{class_name} Sample Images")
        plt.tight_layout()
        plt.show()

# 6. Final Summary
print("\n" + "=" * 50)
print("             FINAL DATASET SUMMARY")
print("=" * 50)

print("Total Valid Images:", total_images)
print("Total Corrupted Images:", total_corrupted)

print("\nDataset Exploration Completed!")
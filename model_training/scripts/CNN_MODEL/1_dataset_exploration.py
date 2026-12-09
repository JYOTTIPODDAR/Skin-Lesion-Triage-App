#  give total image count in the dataset
import os

# Step 1: Dataset path
dataset_path = "../dataset"

# Step 2: Initialize total images
total_images = 0

# Step 3: Read class folders
for class_name in sorted(os.listdir(dataset_path)):

    class_path = os.path.join(dataset_path, class_name)

    if os.path.isdir(class_path):

        images = [
            img for img in os.listdir(class_path)
            if img.lower().endswith((".jpg", ".jpeg", ".png"))
        ]

        count = len(images)
        total_images += count

        print(f"{class_name}: {count} images")

# Step 4: Display total
print("\nTotal Images:", total_images)

import os
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SOURCE_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "../../dataset")
)

DEST_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset/Skin")
)

os.makedirs(DEST_DIR, exist_ok=True)

valid_extensions = (".jpg", ".jpeg", ".png")

total_images = 0

for class_name in os.listdir(SOURCE_DIR):

    class_path = os.path.join(SOURCE_DIR, class_name)

    if not os.path.isdir(class_path):
        continue

    for image_name in os.listdir(class_path):

        if image_name.lower().endswith(valid_extensions):

            source = os.path.join(class_path, image_name)

            # Unique filename to avoid overwriting
            new_name = f"{class_name}_{image_name}"

            destination = os.path.join(DEST_DIR, new_name)

            if not os.path.exists(destination):
                shutil.copy2(source, destination)
                total_images += 1

print("Skin dataset copying completed!")
print("Total images copied:", total_images)
print("Destination:", DEST_DIR)
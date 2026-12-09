
import os
import hashlib
import shutil
from PIL import Image

# 1. Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SOURCE_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset")
)

CLEANED_DIR = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset_cleaned")
)

CLASSES = ["Skin", "Non_Skin"]
VALID_EXTENSIONS = (".jpg", ".jpeg", ".png")

os.makedirs(CLEANED_DIR, exist_ok=True)

# 2. Cleaning Process
total_valid = 0
total_corrupted = 0
total_duplicates = 0

print("=" * 45)
print("       VALIDATOR DATA CLEANING")
print("=" * 45)

for class_name in CLASSES:

    source_class = os.path.join(SOURCE_DIR, class_name)
    destination_class = os.path.join(CLEANED_DIR, class_name)

    os.makedirs(destination_class, exist_ok=True)

    seen_hashes = set()

    valid_count = 0
    corrupted_count = 0
    duplicate_count = 0

    if not os.path.exists(source_class):
        print(f"Folder not found: {source_class}")
        continue

    for image_name in os.listdir(source_class):

        if not image_name.lower().endswith(VALID_EXTENSIONS):
            continue

        source_path = os.path.join(source_class, image_name)

        try:
            # 3. Verify Image
            with Image.open(source_path) as image:
                image.verify()

            # 4. Calculate Image Hash
            with open(source_path, "rb") as file:
                image_hash = hashlib.md5(
                    file.read()
                ).hexdigest()

            # 5. Check Duplicate
            if image_hash in seen_hashes:
                duplicate_count += 1
                continue

            seen_hashes.add(image_hash)

            # 6. Copy Valid Image
            destination_path = os.path.join(
                destination_class, image_name
            )

            shutil.copy2(source_path, destination_path)

            valid_count += 1

        except Exception:
            corrupted_count += 1

    total_valid += valid_count
    total_corrupted += corrupted_count
    total_duplicates += duplicate_count

    print(f"\nClass: {class_name}")
    print("Valid Images:", valid_count)
    print("Corrupted Images:", corrupted_count)
    print("Duplicate Images:", duplicate_count)

# 7. Final Summary
print("\n" + "=" * 45)
print("          CLEANING SUMMARY")
print("=" * 45)

print("Total Valid Images:", total_valid)
print("Total Corrupted Images:", total_corrupted)
print("Total Duplicate Images:", total_duplicates)

print("\nCleaned dataset saved at:")
print(CLEANED_DIR)

print("\nData Cleaning Completed!")
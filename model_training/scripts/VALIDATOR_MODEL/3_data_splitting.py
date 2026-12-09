
import os
import shutil
from sklearn.model_selection import train_test_split

# 1. Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset_cleaned")
)

OUTPUT_PATH = os.path.abspath(
    os.path.join(BASE_DIR, "../../validator_dataset_split")
)

CLASSES = ["Skin", "Non_Skin"]
SEED = 42

# 2. Create split folders
for split in ["train", "validation", "test"]:
    for class_name in CLASSES:
        os.makedirs(
            os.path.join(OUTPUT_PATH, split, class_name),
            exist_ok=True
        )

# 3. Collect image paths and labels
image_paths = []
labels = []

for label, class_name in enumerate(CLASSES):

    class_path = os.path.join(DATASET_PATH, class_name)

    for image_name in os.listdir(class_path):

        if image_name.lower().endswith(
            (".jpg", ".jpeg", ".png")
        ):
            image_paths.append(
                os.path.join(class_path, image_name)
            )
            labels.append(label)

print("Total Images:", len(image_paths))

# 4. Split 70% training and 30% temporary
X_train, X_temp, y_train, y_temp = train_test_split(
    image_paths,
    labels,
    test_size=0.30,
    random_state=SEED,
    stratify=labels
)

# 5. Split temporary into 15% validation and 15% testing
X_val, X_test, y_val, y_test = train_test_split(
    X_temp,
    y_temp,
    test_size=0.50,
    random_state=SEED,
    stratify=y_temp
)

# 6. Copy images into respective folders
def copy_images(paths, split_name):

    for image_path in paths:

        class_name = os.path.basename(
            os.path.dirname(image_path)
        )

        destination = os.path.join(
            OUTPUT_PATH,
            split_name,
            class_name,
            os.path.basename(image_path)
        )

        shutil.copy2(image_path, destination)


copy_images(X_train, "train")
copy_images(X_val, "validation")
copy_images(X_test, "test")

# 7. Display split summary
print("\nDATASET SPLITTING SUMMARY")
print("-" * 40)

print("Training Images:", len(X_train))
print("Validation Images:", len(X_val))
print("Testing Images:", len(X_test))

for split in ["train", "validation", "test"]:

    print(f"\n{split.upper()}")

    for class_name in CLASSES:

        folder = os.path.join(
            OUTPUT_PATH, split, class_name
        )

        count = len(os.listdir(folder))

        print(f"{class_name}: {count}")

print("\nDataset Splitting Completed!")
print("Saved at:", OUTPUT_PATH)
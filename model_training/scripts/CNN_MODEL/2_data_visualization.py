
import os
import matplotlib.pyplot as plt

# Dataset path
dataset_path = "../dataset"

class_names = []
image_counts = []

# Count images in each class
for class_name in sorted(os.listdir(dataset_path)):

    class_path = os.path.join(dataset_path, class_name)

    if os.path.isdir(class_path):

        images = [
            img for img in os.listdir(class_path)
            if img.lower().endswith((".jpg", ".jpeg", ".png"))
        ]

        class_names.append(class_name)
        image_counts.append(len(images))

# Display class distribution
plt.figure(figsize=(10, 5))

plt.bar(class_names, image_counts)

plt.xlabel("Skin Disease Classes")
plt.ylabel("Number of Images")
plt.title("Dataset Class Distribution")

plt.xticks(rotation=45)
plt.tight_layout()

# Save graph
plt.savefig("../results/class_distribution.png")

plt.show()
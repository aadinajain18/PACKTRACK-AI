import cv2
import os
import albumentations as A
import numpy as np

# Define the augmentation pipeline
# This simulates real-world retail environments: bad lighting, motion blur, and angles
transform = A.Compose([
    # Simulate different lighting conditions
    A.RandomBrightnessContrast(brightness_limit=0.2, contrast_limit=0.2, p=0.7),
    A.HueSaturationValue(hue_shift_limit=20, sat_shift_limit=30, val_shift_limit=20, p=0.5),
    
    # Simulate glare from plastic packaging
    A.RandomSunFlare(flare_roi=(0, 0, 1, 0.5), angle_lower=0, angle_upper=1, num_flare_circles_lower=1, num_flare_circles_upper=2, src_radius=100, src_color=(255, 255, 255), p=0.2),
    
    # Simulate motion blur from a moving conveyor belt or shaky camera
    A.MotionBlur(blur_limit=7, p=0.3),
    A.GaussNoise(var_limit=(10.0, 50.0), p=0.3),
    
    # Simulate items placed at weird angles
    A.ShiftScaleRotate(shift_limit=0.0625, scale_limit=0.1, rotate_limit=45, p=0.8),
    A.HorizontalFlip(p=0.5),
])

def augment_dataset(input_dir, output_dir, num_augmented_per_image=5):
    """
    Reads all images in input_dir, applies augmentation, and saves them to output_dir.
    Use this on 'Hard Negatives' (images the model failed on).
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    valid_extensions = {".jpg", ".jpeg", ".png"}

    for filename in os.listdir(input_dir):
        ext = os.path.splitext(filename)[1].lower()
        if ext not in valid_extensions:
            continue

        img_path = os.path.join(input_dir, filename)
        image = cv2.imread(img_path)
        if image is None:
            continue

        # Convert to RGB (Albumentations expects RGB)
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Save original image in the output folder too
        base_name = os.path.splitext(filename)[0]
        orig_output_path = os.path.join(output_dir, f"{base_name}_orig.jpg")
        cv2.imwrite(orig_output_path, cv2.cvtColor(image, cv2.COLOR_RGB2BGR))

        # Generate augmented versions
        for i in range(num_augmented_per_image):
            augmented = transform(image=image)
            aug_img = augmented["image"]
            
            aug_output_path = os.path.join(output_dir, f"{base_name}_aug_{i}.jpg")
            # Convert back to BGR for saving with OpenCV
            cv2.imwrite(aug_output_path, cv2.cvtColor(aug_img, cv2.COLOR_RGB2BGR))

    print(f"Augmentation complete. Images saved to {output_dir}")

if __name__ == "__main__":
    print("PackTrack Data Augmentation Pipeline")
    print("------------------------------------")
    # Example usage:
    # input_folder = "dataset/hard_negatives/rotten_grapes"
    # output_folder = "dataset/augmented/rotten_grapes"
    # augment_dataset(input_folder, output_folder, num_augmented_per_image=5)
    print("Edit the script to set your input and output directories.")

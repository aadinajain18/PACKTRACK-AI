import os
import glob
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications.mobilenet import preprocess_input
from PIL import Image

# 1. Define Paths
MODEL_PATH = "src/models/freshness_detection_model.keras"
NEW_MODEL_PATH = "src/models/freshness_detection_model_v2.keras"
IMAGES_DIR = "training_data/images"
LABELS_DIR = "training_data/labels"

# 2. Match the exact 28 classes your model was built on
class_indices = {
    "FreshApple": 0, "FreshBanana": 1, "FreshCapsicum": 2, "FreshCarrot": 3,
    "FreshCucumber": 4, "FreshGrape": 5, "FreshGuava": 6, "FreshLadyfinger": 7,
    "FreshMango": 8, "FreshOrange": 9, "FreshPomegranate": 10, "FreshPotato": 11,
    "FreshStrawberry": 12, "FreshTomato": 13, "RottenApple": 14, "RottenBanana": 15,
    "RottenCapsicum": 16, "RottenCarrot": 17, "RottenCucumber": 18, "RottenGrape": 19,
    "RottenGuava": 20, "RottenLadyfinger": 21, "RottenMango": 22, "RottenOrange": 23,
    "RottenPomegranate": 24, "RottenPotato": 25, "RottenStrawberry": 26, "RottenTomato": 27,
}

def parse_user_label(user_text):
    """ Tries to match what you typed in the UI to the official 28 classes """
    text = user_text.lower().replace(" ", "")
    is_rotten = "rotten" in text or "bad" in text or "expired" in text
    
    # Try to find the fruit name
    for cls_name in class_indices.keys():
        fruit_part = cls_name.replace("Fresh", "").replace("Rotten", "").lower()
        if fruit_part in text:
            prefix = "Rotten" if is_rotten else "Fresh"
            return prefix + cls_name.replace("Fresh", "").replace("Rotten", "")
            
    return None # Unrecognized

def load_active_learning_data():
    X = []
    y = []
    
    image_files = glob.glob(os.path.join(IMAGES_DIR, "*.jpg")) + glob.glob(os.path.join(IMAGES_DIR, "*.png"))
    
    if len(image_files) == 0:
        print("No training data found! Go to the Digital Records page and click 'Fix Error' first.")
        return None, None
        
    for img_path in image_files:
        filename = os.path.basename(img_path)
        label_path = os.path.join(LABELS_DIR, filename.replace(".jpg", ".txt").replace(".png", ".txt"))
        
        if not os.path.exists(label_path):
            continue
            
        with open(label_path, "r") as f:
            user_label = f.read().strip()
            
        final_class = parse_user_label(user_label)
        if final_class and final_class in class_indices:
            print(f"Loading {filename} -> Mapped to {final_class}")
            # Preprocess Image
            img = Image.open(img_path).resize((224, 224)).convert("RGB")
            img_array = image.img_to_array(img)
            img_array = preprocess_input(img_array)
            
            X.append(img_array)
            y.append(class_indices[final_class])
        else:
            print(f"Skipped {filename} - Could not map '{user_label}' to a known class.")
            
    if len(X) == 0: return None, None
    
    return np.array(X), tf.keras.utils.to_categorical(y, num_classes=28)


def retrain_model():
    print("--- PackTrack Active Learning Engine ---")
    print("Scanning for user corrections in training_data/ ...")
    
    X_train, y_train = load_active_learning_data()
    
    if X_train is None:
        return
        
    print(f"\nFound {len(X_train)} valid corrected images.")
    print("Loading Core AI Model...")
    
    # Load the current AI brain
    model = load_model(MODEL_PATH)
    
    # Compile with a VERY low learning rate so we don't cause "Catastrophic Forgetting"
    # We just want to "fine-tune" it with the new corrections
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5), 
        loss='categorical_crossentropy', 
        metrics=['accuracy']
    )
    
    print("\nStarting Transfer Learning (Fine-Tuning)...")
    # Train the model on your corrected images!
    # We use multiple epochs so it memorizes the tricky examples
    model.fit(X_train, y_train, epochs=10, batch_size=4)
    
    print("\nTraining Complete! Saving new model...")
    model.save(NEW_MODEL_PATH)
    print(f"Success! Model V2 saved to {NEW_MODEL_PATH}")
    print("To use the new model, update 'model_path' in src/scripts/freshness_detection.py to point to '_v2.keras'!")


if __name__ == "__main__":
    retrain_model()

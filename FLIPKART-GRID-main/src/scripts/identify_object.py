import tensorflow as tf
import numpy as np
from tensorflow.keras.models import load_model
from PIL import Image

# Step 2: Load Models
fine_tuned_model = load_model("src/models/identification_mobilenet_finetuned.keras")
base_model = load_model("src/models/identification_mobilenet_v2.keras")

# Define the classes for your fine-tuned model
fine_tuned_classes = {
    "Apple": 0,
    "Carrot": 1,
    "FMCG": 2,
    "Grape": 3,
    "Guava": 4,
    "Ladyfinger": 5,
    "Mango": 6,
    "Potato": 7,
    "Tomato": 8,
}

# Define the classes you want the integrated model to detect
integrated_classes = [
    "Apple",
    "Banana",
    "Grape",
    "Guava",
    "Mango",
    "Orange",
    "Pomegranate",
    "Strawberry",
    "Bell Pepper",
    "Carrot",
    "Cucumber",
    "Ladyfinger",
    "Potato",
    "Tomato",
]


# Step 3: Preprocessing function for MobileNet
def preprocess_image(image_array):
    img = Image.fromarray(image_array)
    img = img.resize((224, 224))
    img_array = np.array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = tf.keras.applications.mobilenet.preprocess_input(img_array)
    return img_array


# Step 4: Prediction function
def predict_image_class(image_array, weight_factor=2.2):
    """
    Predict the class of an image using the fine-tuned and base models.
    """
    # Preprocess the image
    img_array = preprocess_image(image_array)

    # Get predictions from fine-tuned model
    fine_tuned_preds = fine_tuned_model.predict(img_array)
    fine_tuned_class_idx = np.argmax(fine_tuned_preds)
    fine_tuned_confidence = np.max(fine_tuned_preds)
    fine_tuned_class = list(fine_tuned_classes.keys())[fine_tuned_class_idx]

    # Get predictions from base MobileNetV2 model
    base_preds = base_model.predict(img_array)
    decoded_preds = tf.keras.applications.mobilenet_v2.decode_predictions(
        base_preds, top=1
    )[0][0]
    base_class = decoded_preds[1]
    base_confidence = decoded_preds[2]

    if base_class.lower() == "bell pepper":
        base_class = "Capsicum"

    # Log the battle between the models
    print(f"--- Model Comparison ---")
    print(f"Fine-tuned: {fine_tuned_class} ({fine_tuned_confidence:.2f})")
    print(f"Base Model: {base_class} ({base_confidence:.2f})")
    print(f"Weighted Base: {base_confidence * weight_factor:.2f}")

    # Store fine-tuned result initially
    is_in_list = any(fine_tuned_class.lower() == item.lower() for item in integrated_classes)
    ans = {
        "class": fine_tuned_class,
        "confidence": fine_tuned_confidence,
        "in_list": is_in_list,
    }

    # Compare with weighted base model
    weighted_base_confidence = base_confidence * weight_factor
    if weighted_base_confidence > ans["confidence"]:
        print(f"RESULT: Base Model Wins!")
        # Keyword-based matching
        is_in_list = False
        for item in integrated_classes:
            if item.lower() in base_class.lower() or base_class.lower() in item.lower():
                is_in_list = True
                break
        
        # Special cases for fruits the specialized models often confuse
        if any(x in base_class.lower() for x in ["raisin", "grape", "buckeye", "berry", "plum"]):
            is_in_list = True
            base_class = "Grape"
        
        if "pineapple" in base_class.lower():
            is_in_list = True
            base_class = "Pineapple"

        if "strawberry" in base_class.lower():
            is_in_list = True
            base_class = "Strawberry"

        if "guava" in base_class.lower():
            is_in_list = True
            base_class = "Guava"

        ans = {
            "class": base_class,
            "confidence": base_confidence,
            "in_list": is_in_list,
        }
    else:
        print(f"RESULT: Fine-tuned Wins!")
        # Also ensure fine-tuned class uses keyword matching
        is_in_list = any(item.lower() in ans["class"].lower() for item in integrated_classes)
        ans["in_list"] = is_in_list

    # Final fallback: if it's clearly a fruit/veg but not specifically named
    if not ans["in_list"] and any(x in base_class.lower() for x in ["fruit", "veg", "berry"]):
        ans["in_list"] = True

    # Return the class with the higher (weighted) confidence
    return ans["class"], ans["confidence"], ans["in_list"]


def identify_object(image_array):
    predicted_class, confidence, in_list = predict_image_class(image_array)
    return predicted_class, confidence, in_list


if __name__ == "__main__":
    image_array = np.array(
        Image.open("src/scripts/image.png")
    )  # Replace this line with your NumPy array image input
    predicted_class, confidence, in_list = predict_image_class(image_array)
    print(f"Predicted class: {predicted_class} with confidence: {confidence:.2f}")
    print(f"Is the predicted class in the list? {in_list}")

# # Example Usage:
# image_array = np.array(
#     Image.open("src/scripts/compressed_8.jpg")
# )  # Replace this line with your NumPy array image input
# predicted_class, confidence = predict_image_class(image_array)
# print(f"Predicted class: {predicted_class} with confidence: {confidence:.2f}")

import socketio
import jsonify
import cv2
import numpy as np
from PIL import Image
from src.scripts.identify_object import identify_object
from src.scripts.freshness_detection import predict_freshness

from src.scripts.ocr import process_image
# from src.scripts.ocr_aws import get_aws_ocr
from src.scripts.ocr_details_openai import get_product_details_from_text


def imageResults(image_array):
    # Convert the input image to a 3-channel RGB image if it's not already
    cv2.imwrite("object.jpg", image_array)
    if image_array.ndim == 2 or image_array.shape[2] == 4:  # if grayscale or RGBA
        image_array = Image.fromarray(image_array).convert("RGB")
        image_array = np.array(image_array)  # Convert back to NumPy array

    # Ensure the image is in the correct format
    if image_array.dtype != np.uint8:
        image_array = image_array.astype(np.uint8)

    # Identify the object
    predicted_class, confidence, in_list = identify_object(image_array)

    print(f"Object: {predicted_class}, Confidence: {confidence}")

    response = {}

    # Perform freshness detection (which also acts as a second identification check)
    (
        freshness_class,
        fresh_sum,
        adjusted_probability,
        freshness_scale,
    ) = predict_freshness(image_array)

    # Cross-validate the name for maximum accuracy
    final_name = predicted_class
    
    # KNOWLEDGE SHIELD: Protect specific identifications from being overridden by generic guesses
    is_special_case = any(x in predicted_class.lower() for x in ["grape", "pineapple", "buckeye", "raisin", "plum", "strawberry", "guava"])
    
    if not is_special_case and predicted_class.lower() != freshness_class.lower():
        # If the identification is weak or the freshness model is very strong, trust the freshness model
        if confidence < 0.6 or fresh_sum > 80:
            final_name = freshness_class

    # Advanced item counting using dynamic contours
    gray = cv2.cvtColor(image_array, cv2.COLOR_BGR2GRAY)
    
    # Use a stronger Blur to remove noise, textures, and small shadows
    blurred = cv2.GaussianBlur(gray, (15, 15), 0)
    
    # Use Otsu's thresholding to automatically find the optimal separation
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    
    # DILATE the thresholded image to physically merge disconnected parts of the SAME fruit.
    # This prevents a Pineapple's crown (leaves) from being counted as a separate second object.
    kernel = np.ones((25, 25), np.uint8)
    dilated = cv2.dilate(thresh, kernel, iterations=2)
    
    contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    item_count = 1
    if contours:
        # Find the largest object on the camera to establish a baseline size
        largest_area = max([cv2.contourArea(c) for c in contours])
        
        # Only count objects that are at least 15% the size of the largest object.
        valid_contours = [c for c in contours if cv2.contourArea(c) > (largest_area * 0.15)]
        item_count = len(valid_contours)

    if item_count == 0: item_count = 1 # Default to 1
    
    # Explicitly disable counting for cluster fruits like Grapes
    if "grape" in final_name.lower():
        pack_size = "Invalid"
    else:
        pack_size = f"{item_count} Item(s)"

    # Re-evaluate in_list just in case the freshness model corrected a bad guess (like "stone" to "Potato")
    known_classes = ["apple", "banana", "grape", "guava", "mango", "orange", "pomegranate", "strawberry", "bell pepper", "carrot", "cucumber", "ladyfinger", "potato", "tomato", "capsicum"]
    in_list = any(x in final_name.lower() for x in known_classes)

    if in_list and (confidence > 0.30 or fresh_sum > 30):
        print(f"Validated Name: {final_name} | Count: {item_count}")
        
        # Calculate percentage score
        if final_name == freshness_class:
            score_pct = f"{int(confidence * 100)}%"
        else:
            # If overridden by freshness, calculate a blended score or use fresh_sum
            score_pct = f"{int(min(100, (fresh_sum / 120) * 100))}%"
            
        response = {
            "name": final_name,
            "brand": "NA",
            "pack_size": pack_size,
            "mfg_date": "NA",
            "exp_date": "NA",
            "mrp": "NA",
            "status": freshness_scale,
            "score": score_pct
        }

    else:
        # Perform OCR if the object is not in the list
        print("Object not in the list")
        ocr_text = process_image(image_array)
        # ocr_text = get_aws_ocr(image_array)
        print(f"OCR Text: {ocr_text}")
        product_details = get_product_details_from_text(ocr_text)
        
        # Since OCR doesn't give a direct confidence score, set it to 100% or N/A
        product_details["score"] = "100%"
        
        print(f"Product Details: {product_details}")
        response = product_details

    print("Sending response")
    print(response)
    return response

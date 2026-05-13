import cv2
import numpy as np
from easyocr import Reader
import os

# Initialize EasyOCR Reader globally to avoid re-initializing on every request
# Added gpu=False if torch is not configured for GPU, but left default for speed
reader = Reader(["en"])

# Advanced Preprocessing function for Retail OCR
def preprocess_image(image):
    # 1. Upscale the image (makes tiny text easier for EasyOCR to read)
    scale_percent = 150 # Upscale by 150%
    width = int(image.shape[1] * scale_percent / 100)
    height = int(image.shape[0] * scale_percent / 100)
    dim = (width, height)
    resized = cv2.resize(image, dim, interpolation=cv2.INTER_CUBIC)

    # 2. Convert to grayscale
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

    # 3. Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
    # This specifically helps with shiny wrappers by equalizing the lighting
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    enhanced_img = clahe.apply(gray)

    # 4. Denoise image (Bilateral filter keeps edges sharp while blurring noise)
    denoised = cv2.bilateralFilter(enhanced_img, 9, 75, 75)

    # 5. Adaptive Thresholding (Better than global Otsu for uneven lighting on packaging)
    binary_img = cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )

    # Convert back to 3-channel image as EasyOCR expects standard inputs
    final_img = cv2.cvtColor(binary_img, cv2.COLOR_GRAY2BGR)

    return final_img


# OCR with EasyOCR
def perform_ocr(image):
    # reader.readtext accepts the numpy array directly
    results = reader.readtext(image, paragraph=True)

    # Extract only the detected text from the results
    detected_text = [text for (_, text) in results]
    return detected_text


# Full processing pipeline
def process_image(image_array):
    # Step 1: Preprocess with Advanced OpenCV
    preprocessed_image = preprocess_image(image_array)

    # Step 2: Perform OCR directly on the preprocessed image
    # (Removed the untrained dummy U-Net that was scrambling the image)
    ocr_results = perform_ocr(preprocessed_image)

    # Step 3: Convert list to string
    ocr_results_text = " ".join(ocr_results)

    # Return OCR results
    return ocr_results_text


if __name__ == "__main__":

    # Example usage
    image = cv2.imread(
        "src/scripts/image.jpg"
    )  # Replace this with your NumPy array input
    image_array = np.array(image)
    ocr_output = process_image(image_array)
    print("............")
    print(ocr_output)

    # Load image
    # image_path = "data/sample_image.jpg"
    # image = cv2.imread(image_path)

    # # Process image
    # ocr_results = process_image(image)
    # print(ocr_results)

import sys
import os
import cv2

# Add root to sys.path to import src
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from src.scripts.ocr import process_image

img = cv2.imread('test_label.png')
print("OCR OUTPUT:")
text = process_image(img)
print(text)

from src.scripts.ocr_details_openai import local_date_parser
print("---")
print("LOCAL PARSER OUTPUT:")
print(local_date_parser(text))

from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 16)
        self.cell(0, 10, "PackTrack AI - Project Summary", align="C", ln=True)
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def chapter_title(self, title):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(0, 51, 102)
        self.cell(0, 10, title, ln=True)
        self.ln(2)

    def chapter_body(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5, text)
        self.ln(5)

pdf = PDF()
pdf.add_page()

intro_text = """PackTrack AI is an AI-powered verification engine designed to replace manual visual inspections in logistics and supply chains. It provides instant, intelligent decisions by analyzing product images to identify items, verify packaging, extract label data, and assess the freshness of perishable goods."""
pdf.chapter_title("1. Introduction & Objective")
pdf.chapter_body(intro_text)

features_text = """- Object Detection: Utilizes MobileNet/YOLOv8 to identify products, count quantities, and verify packaging in real-time.
- Freshness Scoring: Performs visual analysis of perishable goods using OpenCV and fine-tuned models to assign a freshness grade (from A+ Super Fresh to D Rotten).
- OCR Extraction: Leverages OCR (AWS OCR / Tesseract) to extract critical alphanumeric data such as Expiry Dates, MRP, and batch codes from labels.
- Verification Engine & Active Learning: A Flask backend makes instant PASS/FAIL decisions. It also includes an Active Learning feedback loop where users can correct errors to continually retrain and improve the AI."""
pdf.chapter_title("2. Core Features")
pdf.chapter_body(features_text)

tech_text = """- Frontend: HTML, Tailwind CSS, JavaScript
- Backend: Flask API (Python) with WebSockets (Socket.IO)
- Database: MongoDB and SQLite (for persistent digital records)
- AI Models: MobileNet (Object & Freshness), YOLOv8, Tesseract/AWS OCR, OpenAI for NLP-based label refinement."""
pdf.chapter_title("3. Technology Stack")
pdf.chapter_body(tech_text)

workflow_text = """1. Capture: A user or camera captures an image.
2. Analyze: The image is sent to the backend. Models run in parallel to detect objects, score freshness, and read text.
3. Decide: The Verification Engine processes outputs and returns an instant PASS/FAIL decision (< 3 seconds).
4. Report & Learn: The system logs the result. If a misclassification occurs, human feedback is recorded in the database to retrain the model."""
pdf.chapter_title("4. System Workflow")
pdf.chapter_body(workflow_text)

pdf.add_page()
qna_text_1 = """Q1: What is the project all about and how does AI reduce manual labour here?
A: PackTrack AI is an automated quality control system for logistics. Normally, workers manually open boxes, count items, inspect fruit rot, and type expiry dates. This AI automates all these visual and data-entry tasks simultaneously in under 3 seconds per parcel, eliminating bottlenecks and human error.

Q2: What is unique about this project?
A: Unlike traditional single-purpose scanners, PackTrack AI features a Multi-AI Engine. It seamlessly combines object detection, text extraction (OCR), visual freshness scoring, and an Active Learning feedback loop into one unified system.

Q3: How is the confidence score/freshness calculated?
A: The system extracts visual features using OpenCV and a fine-tuned MobileNet model, analyzing spoilage indicators like color degradation and texture changes. The model outputs a probability (e.g., 92% confidence). This percentage is mapped to our grading scale (e.g., >90% is A+ Super Fresh).

Q4: What were the major challenges faced during development?
A: 1) Integrating multiple heavy AI models to run in parallel without causing major latency. 2) Handling poor lighting and blurry images, which we solved using extensive Data Augmentation (Albumentations). 3) Extracting text from curved or crumpled packaging using OCR.

Q5: Did you train the models from scratch or use pre-trained models?
A: We used Transfer Learning. We took pre-trained models like YOLOv8 and MobileNet (which already know how to extract base features) and fine-tuned them on specific retail datasets. This drastically reduced the required computational power and training time while boosting accuracy."""

pdf.chapter_title("5. Potential Examiner Questions (Viva/Defense) - Part 1")
pdf.chapter_body(qna_text_1)

pdf.add_page()
qna_text_2 = """Q6: Why did you choose Flask for the backend?
A: Flask is lightweight, highly flexible, and perfectly suited for a microservice architecture where the primary goal is serving AI inferences via APIs. It also integrates seamlessly with Socket.IO for the real-time camera feed.

Q7: How do you measure the accuracy of your system?
A: We evaluate object detection using Mean Average Precision (mAP) and F1-score (balancing precision and recall). For freshness, we evaluate classification accuracy and confusion matrices. For OCR, we look at the Character Error Rate (CER).

Q8: How does the Active Learning (Feedback Loop) work?
A: We implemented a persistent SQLite database to log all inferences. If the AI makes a mistake, a user can submit feedback correcting it. These "hard negatives" are collected and automatically fed back into a retraining pipeline, meaning the system continuously learns and improves over time.

Q9: What happens if the OCR fails to read a label?
A: The Intelligent Verification Engine acts as a safety net. If OCR cannot extract critical data (like an Expiry Date), the system immediately flags the parcel with a "FAIL - Label Unreadable" status, redirecting it to a human for manual review.

Q10: How scalable is this project for real-world deployment?
A: The API-first, modular design means the AI models, backend, and database are decoupled. For production, the Flask app can be scaled using Gunicorn/uWSGI, and the inference models can be deployed on cloud GPU instances (AWS/GCP) or pushed to edge devices (like ESP32 cameras)."""

pdf.chapter_title("5. Potential Examiner Questions (Viva/Defense) - Part 2")
pdf.chapter_body(qna_text_2)

pdf.add_page()
qna_text_3 = """Q11: How is the coding done and how do the scripts interact?
A: The project follows a highly modular Python architecture. `app.py` serves as the main controller handling web requests and WebSockets. When an image is received, it is passed to `analyzer.py`, which then acts as a router. It sends the image to standalone specialized scripts (e.g., `identify_object.py` for YOLO/MobileNet, `freshness_detection.py` for OpenCV, and `ocr.py` for text extraction). The results are then aggregated and sent back to the frontend.

Q12: What datasets were used to train the models?
A: The models were trained using multiple open-source Kaggle and Roboflow datasets, including "Fresh and Stale Classification", "Fruits and Vegetables Dataset", and custom "Supermarket Groceries" datasets. We consolidated these into a unified YOLO format and applied data augmentation (like adjusting brightness, adding noise, and rotating) using Albumentations to simulate real-world retail environments.

Q13: Which API keys are used in this project and how do they work?
A: The project leverages two main external APIs via environment variables (.env):
1. AWS Credentials: Used to connect to Amazon Textract (AWS OCR) for extracting raw, messy text from product labels.
2. OpenAI API Key: Used to send the raw OCR text to a Large Language Model (LLM). The LLM cleans up the text, structures it, and accurately parses out specific fields like "Brand", "MRP", and "Expiry Date" with high precision."""

pdf.chapter_title("5. Potential Examiner Questions (Viva/Defense) - Part 3")
pdf.chapter_body(qna_text_3)

future_text = """- Edge Deployment: Running lightweight models directly on low-cost IoT cameras (ESP32).
- Continuous CI/CD Training: Fully automating the active learning pipeline on the cloud.
- Advanced Analytics: Real-time tracking of vendor scorecards and SLA compliance."""
pdf.chapter_title("6. Future Scope")
pdf.chapter_body(future_text)

pdf.output("PackTrack_AI_Project_Summary.pdf")

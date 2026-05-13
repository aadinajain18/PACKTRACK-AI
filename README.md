<div align="center">
  <img src="FLIPKART-GRID-main/static/img/logo.png" alt="PackTrack AI Logo" width="120" />
  <h1>PackTrack AI</h1>
  <p><strong>Next-Gen Quality Control & Automated Inventory Management Powered by Computer Vision</strong></p>
  
  <p>
    <a href="https://packtrack-kp15sqzfx-2k22cse2212880-1507s-projects.vercel.app" target="_blank">
      <img src="https://img.shields.io/badge/Live_Deployment-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white" alt="Live Deployment" />
    </a>
  </p>
</div>

---

## 📌 About PackTrack AI

**PackTrack AI** is a state-of-the-art, enterprise-grade AI system engineered to revolutionize supply chain inspections and automated inventory management. By orchestrating a sophisticated dual-model computer vision pipeline and an event-driven WebSocket architecture, PackTrack intelligently identifies products, executes high-precision produce freshness grading, and performs advanced Optical Character Recognition (OCR) to extract critical label data with pinpoint accuracy.

Built for scale and industrial impact, PackTrack seamlessly processes both real-time video feeds and static images. It delivers instantaneous, high-fidelity analytics directly to a live WebSockets dashboard—effectively eliminating human error and the need for manual quality control checks in high-throughput environments.

**🚀 Live Demo:** [View PackTrack AI on Vercel](https://packtrack-kp15sqzfx-2k22cse2212880-1507s-projects.vercel.app)
*(Note: Vercel serverless size limits may restrict heavy ML backend processes, but the complete frontend and architecture are live.)*

## 🚀 Key Features

### 🔍 Cross-Model Verification
Our dual-model pipeline combines fine-tuned specialized recognition with general-purpose AI, effectively eliminating misidentifications between similar objects (e.g., Tomatoes vs. Oranges).

### 🌿 Strict Quality Grading
Equipped with an ultra-sensitive rot and freshness detection neural network, PackTrack accurately grades produce on a standard industrial scale:
- **A+ (Super Fresh)**: 90% – 100%
- **A (Fresh)**: 80% – 89%
- **B (Medium Fresh)**: 60% – 79%
- **C (Stale)**: 40% – 59%
- **D (Rotten)**: < 40%

### 📅 Smart OCR Extraction
PackTrack utilizes advanced offline and cloud-based Optical Character Recognition (OCR) backed by NLP to automatically interpret manufacturing dates, expiry dates, brands, and MRPs directly from complex packaging, using regular expressions to actively flag expired inventory.

### 📊 Real-Time WebSocket Dashboard
The moment an item is scanned or an image uploaded, results are broadcast instantly via WebSockets to the Live Analytics Dashboard. Track status, dates, and item counts simultaneously with zero refresh latency.

## 🛠️ Technology Stack

- **Backend Architecture**: Python, Flask, Socket.io
- **Computer Vision & AI**: OpenCV, MobileNet (Base & Fine-Tuned), EasyOCR, AWS Textract, OpenAI API
- **Frontend Presentation**: Tailwind CSS, HTML5, Vanilla JavaScript
- **Database / Data Storage**: SQLite (Permanent structured records)

## ⚙️ Quick Start Guide

### 1. Clone the Repository
```bash
git clone https://github.com/aadinajain18/PACKTRACK-AI.git
cd PACKTRACK-AI
```

### 2. Environment Setup
Create a virtual environment and install the required dependencies:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configuration
Ensure your `.env` file is configured with the necessary API keys (AWS/OpenAI) for the OCR and NLP pipeline:
```env
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
OPENAI_API_KEY=your_openai_key
```

### 4. Launch the Platform
```bash
python app.py
```
Open your browser and navigate to `http://localhost:3100/` to access the PackTrack AI dashboard.

## 📂 System Architecture

- `app.py`: The application entry point orchestrating Flask routes and bidirectional WebSocket events.
- `analyzer.py`: The core intelligence routing engine that processes images through appropriate models.
- `src/scripts/identify_object.py`: MobileNet-based generic object detection.
- `src/scripts/freshness_detection.py`: Fine-tuned produce grading logic.
- `src/scripts/ocr_aws.py` & `ocr_details_openai.py`: Intelligent text extraction and categorization via LLM.
- `database.py`: Robust data management and retrieval logic for permanent system records.

## 📈 Future Roadmap

- Expansion of supported fruit/vegetable classes for broader agricultural use-cases.
- Multi-camera orchestration for continuous factory-line conveyor belt scanning.
- Integration of Active Learning to automatically flag and correct edge-case misidentifications, retraining models autonomously.

## 📄 License
This project is licensed under the MIT License.

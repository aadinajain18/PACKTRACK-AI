from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO
import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image
import matplotlib.pyplot as plt
from src.controller.analyze_image import imageResults

# Import new database logic
from database import create_package, save_item, get_all_records, submit_feedback

app = Flask(__name__)
socketio = SocketIO(app)

# Default route
@app.route("/")
def index():
    return render_template("index.html")

# Route to serve the camera feed page
@app.route("/detect")
def detect():
    return render_template("detect.html")

# Route to serve the results page
@app.route("/results")
def results():
    return render_template("results.html")

# Route to serve the Digital Records page
@app.route("/records")
def records():
    # Fetch all nested packages and items from the DB
    packages = get_all_records()
    return render_template("records.html", packages=packages)

# Route to generate a new package ID
@app.route("/api/package/new", methods=["POST"])
def new_package():
    pkg_id = create_package()
    return jsonify({"package_id": pkg_id})

# Active Learning Feedback Route
@app.route("/api/feedback", methods=["POST"])
def api_feedback():
    data = request.json
    item_id = data.get("item_id")
    corrected_label = data.get("corrected_label")
    if submit_feedback(item_id, corrected_label):
        return jsonify({"status": "success", "message": "Feedback submitted to training loop."})
    return jsonify({"status": "error"}), 400

# Route to handle image analysis
@app.route("/analyze", methods=["POST"])
def analyze_image():
    import uuid
    # Get the base64 image string and optional package_id
    image_data = request.form.get("image")
    package_id = request.form.get("package_id")
    
    image = Image.open(BytesIO(base64.b64decode(image_data.split(",")[1])))

    # Convert image to OpenCV format
    opencv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    image_array = np.array(image)

    # Perform image analysis
    print("Performing image analysis...")
    results = imageResults(image_array)

    # Save to the Digital Record Database if a package session is active
    if package_id:
        # Save image uniquely for retraining purposes
        unique_filename = f"{uuid.uuid4().hex}.jpg"
        image_path = f"static/uploads/{unique_filename}"
        cv2.imwrite(image_path, opencv_image)
        
        print(f"Saving item to Package: {package_id}")
        item_id = save_item(package_id, results, image_path)
        results["id"] = item_id # Add ID to results so UI can use it for feedback
    else:
        cv2.imwrite("image.jpg", opencv_image)

    socketio.emit("results_channel", {"objects": results})

    return jsonify({"status": "Image received and analyzed"})

if __name__ == "__main__":
    socketio.run(app, debug=True, port=3100)

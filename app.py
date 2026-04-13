import blockchain
import sqlite3
from flask import Flask, render_template, request
import tensorflow as tf
import numpy as np
from tensorflow.keras.preprocessing import image
import hashlib
import os

app = Flask(__name__)

# Load trained model
model = tf.keras.models.load_model("model/deepfake_model.h5")

# Upload folder
UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Upload and prediction
@app.route("/upload", methods=["POST"])
def upload():

    file = request.files["file"]
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    import cv2
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )
    img_cv = cv2.imread(filepath)
    gray   = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
    faces  = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

    if len(faces) == 0:
        # No face found — don't run model
        return render_template("no_face.html",
            filename=file.filename,
            filepath=filepath
        )

    # Prepare image for prediction
    img = image.load_img(filepath, target_size=(128, 128))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0) / 255.0

    prediction = model.predict(img_array)

    confidence = float(prediction[0][0])

    if confidence > 0.5:
        result = "REAL"
        display_confidence = confidence
    else:
        result = "FAKE (Deepfake)"
        display_confidence = 1 - confidence


    # Generate SHA256 hash
    with open(filepath, "rb") as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()

    # Save result in database
    conn = sqlite3.connect("predictions.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO results (image_name, prediction, confidence) VALUES (?, ?, ?)",
        (file.filename, result, confidence)
    )

    conn.commit()
    conn.close()
#   create a new blockchain block for this prediction
    block = blockchain.add_block(
        image_name=file.filename,
        prediction=result,
        confidence=confidence,
        image_hash=file_hash
    )
    return render_template("result.html",
        filename=file.filename,
        filepath=filepath,
        result=result,
        confidence=confidence,
        file_hash=file_hash,
        block=block
    )
# History page (shows stored predictions)
@app.route("/history")
def history():

    conn = sqlite3.connect("predictions.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM results")
    data = cursor.fetchall()

    conn.close()

    return render_template("history.html", data=data)
#  — new blockchain viewer route
@app.route("/blockchain")
def view_blockchain():
    chain = blockchain.load_chain()
    is_valid = blockchain.is_chain_valid()
    return render_template("blockchain.html", chain=chain, is_valid=is_valid)


# Run the Flask app
if __name__ == "__main__":
    app.run(debug=False, use_reloader=False)
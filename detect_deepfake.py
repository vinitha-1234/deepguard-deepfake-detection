import cv2
import numpy as np
from tensorflow.keras.models import load_model

model = load_model("model/deepfake_model.h5")


def predict_image(image_path):

    img = cv2.imread(image_path)
    img = cv2.resize(img, (128,128))
    img = img / 255.0

    img = np.reshape(img, (1,128,128,3))

    prediction = model.predict(img)

    if prediction > 0.5:
        return "Deepfake"
    else:
        return "Real"
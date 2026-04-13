import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import os

TRAIN_DIR  = "small_dataset/train"
VALID_DIR  = "small_dataset/valid"
MODEL_PATH = "model/deepfake_model.h5"
IMG_SIZE   = (64, 64)    # ✅ reduced from 128 to 64 — uses 4x less RAM
BATCH_SIZE = 8           # ✅ reduced from 16 to 8 — less RAM per batch
EPOCHS     = 15

train_datagen = ImageDataGenerator(
    rescale=1./255,
    horizontal_flip=True,
    rotation_range=10,
    zoom_range=0.1
)
valid_datagen = ImageDataGenerator(rescale=1./255)

train_gen = train_datagen.flow_from_directory(
    TRAIN_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='binary'
)
valid_gen = valid_datagen.flow_from_directory(
    VALID_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    class_mode='binary'
)

print("\nClass mapping:", train_gen.class_indices)

# Very simple lightweight model
model = Sequential([
    Conv2D(16, (3,3), activation='relu', input_shape=(64,64,3)),
    MaxPooling2D(2,2),

    Conv2D(32, (3,3), activation='relu'),
    MaxPooling2D(2,2),

    Conv2D(64, (3,3), activation='relu'),
    MaxPooling2D(2,2),

    Flatten(),
    Dense(64, activation='relu'),
    Dropout(0.3),
    Dense(1, activation='sigmoid')
])

model.compile(
    optimizer='adam',
    loss='binary_crossentropy',
    metrics=['accuracy']
)

model.summary()

early_stop = EarlyStopping(
    monitor='val_accuracy',
    patience=5,
    restore_best_weights=True,
    verbose=1
)

os.makedirs("model", exist_ok=True)
checkpoint = ModelCheckpoint(
    MODEL_PATH,
    monitor='val_accuracy',
    save_best_only=True,
    verbose=1
)

print("\nStarting lightweight training...")
print("Image size: 64x64 — uses much less RAM\n")

history = model.fit(
    train_gen,
    epochs=EPOCHS,
    validation_data=valid_gen,
    callbacks=[early_stop, checkpoint]
)

best_acc = max(history.history['val_accuracy'])
print(f"\nTraining complete!")
print(f"Best accuracy: {best_acc:.4f} ({best_acc*100:.1f}%)")
print(f"Class mapping: {train_gen.class_indices}")
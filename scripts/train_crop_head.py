"""Crop-specific MobileNetV2 head trainer for Rice and Wheat (Krushi AI).

Keeps models/plant_disease_mobilenetv2_v3_field.keras (38 classes) untouched.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import tensorflow as tf


def build_crop_head_model(num_classes: int, lr: float = 1e-4) -> tf.keras.Model:
    base = tf.keras.applications.MobileNetV2(
        input_shape=(224, 224, 3), include_top=False, weights="imagenet"
    )
    base.trainable = False
    inputs = tf.keras.Input(shape=(224, 224, 3))
    x = tf.keras.applications.mobilenet_v2.preprocess_input(inputs)
    x = base(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dropout(0.25)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax")(x)
    model = tf.keras.Model(inputs, outputs)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=lr),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def main() -> None:
    parser = argparse.ArgumentParser(description="Train crop-specific MobileNetV2 head")
    parser.add_argument("--crop", choices=["rice", "wheat"], required=True)
    parser.add_argument("--num-classes", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    model = build_crop_head_model(args.num_classes)
    print(json.dumps({"crop": args.crop, "params": model.count_params(), "output_shape": list(model.output_shape)}))


if __name__ == "__main__":
    main()

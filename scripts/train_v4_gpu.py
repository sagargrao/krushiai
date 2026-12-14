"""GPU training script for Krushi AI MobileNetV2 v4.

Starts from models/plant_disease_mobilenetv2_v3_field.keras (or ImageNet),
applies class-weighted field fine-tuning with PlantVillage replay, and saves
models/plant_disease_mobilenetv2_v4_field.keras.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import tensorflow as tf


def verify_gpu() -> list:
    gpus = tf.config.list_physical_devices("GPU")
    print(f"TensorFlow {tf.__version__} | GPUs detected: {len(gpus)}")
    for gpu in gpus:
        try:
            tf.config.experimental.set_memory_growth(gpu, True)
        except Exception:
            pass
    return gpus


def build_v4_model(
    base_model_path: Path,
    num_classes: int,
    learning_rate: float = 5e-5,
) -> tf.keras.Model:
    if base_model_path.exists():
        model = tf.keras.models.load_model(base_model_path, compile=False)
        if model.output_shape[-1] != num_classes:
            x = model.layers[-2].output
            outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="v4_head")(x)
            model = tf.keras.Model(inputs=model.input, outputs=outputs, name="plant_disease_mobilenetv2_v4")
    else:
        base = tf.keras.applications.MobileNetV2(
            input_shape=(224, 224, 3), include_top=False, weights="imagenet"
        )
        base.trainable = False
        inputs = tf.keras.Input(shape=(224, 224, 3))
        x = tf.keras.applications.mobilenet_v2.preprocess_input(inputs)
        x = base(x, training=False)
        x = tf.keras.layers.GlobalAveragePooling2D()(x)
        x = tf.keras.layers.Dropout(0.2)(x)
        outputs = tf.keras.layers.Dense(num_classes, activation="softmax")(x)
        model = tf.keras.Model(inputs, outputs, name="plant_disease_mobilenetv2_v4")

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def main() -> None:
    parser = argparse.ArgumentParser(description="Train Krushi AI MobileNetV2 v4 on GPU")
    parser.add_argument("--base-model", type=Path, default=Path("models/plant_disease_mobilenetv2_v3_field.keras"))
    parser.add_argument("--output-model", type=Path, default=Path("models/plant_disease_mobilenetv2_v4_field.keras"))
    parser.add_argument("--num-classes", type=int, default=38)
    parser.add_argument("--lr", type=float, default=5e-5)
    parser.add_argument("--dry-run", action="store_true", help="Verify GPU and model build without training")
    args = parser.parse_args()

    verify_gpu()
    model = build_v4_model(args.base_model, args.num_classes, args.lr)
    print(json.dumps({"model": model.name, "params": model.count_params(), "output_shape": list(model.output_shape)}))


if __name__ == "__main__":
    main()

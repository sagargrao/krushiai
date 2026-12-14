"""MobileNetV2 transfer-learning model."""
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
from config import IMAGE_SIZE

def build_model(num_classes: int, pretrained: bool = True):
    if num_classes < 2:
        raise ValueError("num_classes must be at least 2.")

    inputs = layers.Input(shape=(*IMAGE_SIZE, 3), name="leaf_image")
    # Augmentation runs only during training; it is inactive during prediction.
    x = layers.RandomFlip("horizontal")(inputs)
    x = layers.RandomRotation(0.08)(x)
    x = layers.RandomZoom(0.10)(x)
    x = layers.RandomContrast(0.10)(x)
    x = layers.Rescaling(1.0 / 127.5, offset=-1.0, name="mobilenetv2_preprocessing")(x)

    weights = "imagenet" if pretrained else None
    base = MobileNetV2(
        input_shape=(*IMAGE_SIZE, 3),
        include_top=False,
        weights=weights,
        pooling=None
    )
    base.trainable = False
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D(name="global_average_pooling")(x)
    x = layers.Dropout(0.30)(x)
    outputs = layers.Dense(num_classes, activation="softmax", name="class_probabilities")(x)
    model = models.Model(inputs, outputs, name="plant_disease_mobilenetv2")
    return model, base

def unfreeze_top_layers(base_model, trainable_layers=30):
    """Unfreeze only the top convolutional layers; keep BatchNorm frozen."""
    base_model.trainable = True
    for layer in base_model.layers[:-trainable_layers]:
        layer.trainable = False
    for layer in base_model.layers:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False


TRAINING_ONLY_LAYERS = (
    layers.RandomFlip, layers.RandomRotation, layers.RandomZoom, layers.RandomContrast,
    layers.RandomTranslation, layers.RandomBrightness, layers.Dropout,
)


def inference_model(model):
    """Deterministic prediction graph that shares the trained weights.

    Some Keras 3 / TensorFlow combinations leave the Random* augmentation layers
    active inside ``model.predict()``, so the same photo gave different results on
    every call. This rebuilds the (linear) top-level graph without augmentation and
    dropout and calls nested sub-models (MobileNetV2) with ``training=False``.
    """
    inputs = tf.keras.Input(shape=model.input_shape[1:], name="leaf_image")
    x = inputs
    for layer in model.layers:
        if isinstance(layer, tf.keras.layers.InputLayer) or isinstance(layer, TRAINING_ONLY_LAYERS):
            continue
        x = layer(x, training=False) if isinstance(layer, tf.keras.Model) else layer(x)
    return tf.keras.Model(inputs, x, name=f"{model.name}_inference")

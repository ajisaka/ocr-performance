from pathlib import Path

import numpy as np
from PIL import Image


def apply_noise(image_path: Path, noise: str | None) -> None:
    if not noise:
        return

    img = Image.open(image_path)
    normalized = noise.lower()

    if normalized == "gaussian":
        img = add_gaussian_noise(img)
    elif normalized in {"salt-pepper", "saltpepper", "sp"}:
        img = add_salt_pepper_noise(img)
    elif normalized == "poisson":
        img = add_poisson_noise(img)
    elif normalized == "speckle":
        img = add_speckle_noise(img)

    img.save(image_path)


def add_gaussian_noise(
    image: Image.Image, mean: float = 0.0, sigma: float = 25.0
) -> Image.Image:
    arr = np.array(image, dtype=np.float32)
    noise = np.random.normal(mean, sigma, arr.shape)
    noisy = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(noisy)


def add_salt_pepper_noise(
    image: Image.Image, salt_prob: float = 0.01, pepper_prob: float = 0.01
) -> Image.Image:
    arr = np.array(image)
    noisy = arr.copy()

    salt_mask = np.random.random(arr.shape[:2]) < salt_prob
    noisy[salt_mask] = 255

    pepper_mask = np.random.random(arr.shape[:2]) < pepper_prob
    noisy[pepper_mask] = 0

    return Image.fromarray(noisy)


def add_poisson_noise(image: Image.Image) -> Image.Image:
    arr = np.array(image, dtype=np.float32)
    noisy = np.random.poisson(arr).astype(np.uint8)
    return Image.fromarray(noisy)


def add_speckle_noise(image: Image.Image, scale: float = 0.1) -> Image.Image:
    arr = np.array(image, dtype=np.float32)
    noise = np.random.randn(*arr.shape) * scale
    noisy = arr + arr * noise
    noisy = np.clip(noisy, 0, 255).astype(np.uint8)
    return Image.fromarray(noisy)

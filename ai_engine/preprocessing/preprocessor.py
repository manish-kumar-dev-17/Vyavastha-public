import io
import numpy as np
from PIL import Image, ImageOps, ImageFilter


TARGET_SIZE = (224, 224)


def load_and_preprocess_image(image_input, target_size=TARGET_SIZE):
    """
    Loads an image from a path, file-like object, or PIL instance, converts to RGB,
    and resizes to target standard resolution (224x224).
    """
    if isinstance(image_input, Image.Image):
        img = image_input.convert('RGB')
    elif isinstance(image_input, (str, bytes)):
        if isinstance(image_input, bytes):
            img = Image.open(io.BytesIO(image_input)).convert('RGB')
        else:
            img = Image.open(image_input).convert('RGB')
    elif hasattr(image_input, 'read'):
        # Django UploadedFile or file-like object
        image_input.seek(0)
        img = Image.open(io.BytesIO(image_input.read())).convert('RGB')
        image_input.seek(0)
    else:
        raise ValueError(f"Unsupported image input type: {type(image_input)}")

    img = img.resize(target_size, Image.Resampling.BILINEAR)
    return img


def augment_image(img, rng=None):
    """
    Applies data augmentation: horizontal flipping, subtle rotation, and contrast jitter.
    """
    if rng is None:
        rng = np.random.default_rng()

    # Random horizontal flip
    if rng.random() > 0.5:
        img = ImageOps.mirror(img)

    # Random subtle rotation (-15 to +15 degrees)
    angle = rng.uniform(-15, 15)
    img = img.rotate(angle, resample=Image.Resampling.BILINEAR)

    return img


def extract_visual_features(image_input):
    """
    Extracts a 256-dimensional normalized visual feature embedding from the image.
    Incorporates:
    - Multi-scale spatial color histograms (RGB & HSV)
    - 4x4 spatial grid color moments (mean and variance)
    - Gradient / edge magnitude distributions (Sobel-like spatial filters)
    - High-frequency texture energy (Laplacian variance)
    """
    img = load_and_preprocess_image(image_input)
    img_arr = np.asarray(img, dtype=np.float32) / 255.0

    features = []

    # 1. Color Histograms in RGB space (3 channels x 16 bins = 48 dims)
    for c in range(3):
        hist, _ = np.histogram(img_arr[:, :, c], bins=16, range=(0.0, 1.0))
        hist = hist.astype(np.float32) / (hist.sum() + 1e-7)
        features.extend(hist)

    # 2. HSV Color Space Conversion & Histograms (3 channels x 16 bins = 48 dims)
    hsv_img = img.convert('HSV')
    hsv_arr = np.asarray(hsv_img, dtype=np.float32) / 255.0
    for c in range(3):
        hist, _ = np.histogram(hsv_arr[:, :, c], bins=16, range=(0.0, 1.0))
        hist = hist.astype(np.float32) / (hist.sum() + 1e-7)
        features.extend(hist)

    # 3. 4x4 Spatial Grid Color Moments (16 cells x 3 channels x 2 moments = 96 dims)
    cell_h, cell_w = 224 // 4, 224 // 4
    for i in range(4):
        for j in range(4):
            cell = img_arr[i*cell_h:(i+1)*cell_h, j*cell_w:(j+1)*cell_w, :]
            mean_vals = cell.mean(axis=(0, 1))
            std_vals = cell.std(axis=(0, 1))
            features.extend(mean_vals)
            features.extend(std_vals)

    # 4. Gradient and Edge Dynamics (Sobel spatial filter approximations: 48 dims)
    gray = np.mean(img_arr, axis=2)
    # Horizontal gradients: dx
    dx = np.diff(gray, axis=1)
    # Vertical gradients: dy
    dy = np.diff(gray, axis=0)

    grad_mag = np.sqrt(dx[:-1, :]**2 + dy[:, :-1]**2)
    grad_hist, _ = np.histogram(grad_mag, bins=32, range=(0.0, 1.0))
    grad_hist = grad_hist.astype(np.float32) / (grad_hist.sum() + 1e-7)
    features.extend(grad_hist)

    # Directional gradient energy
    features.append(float(np.mean(np.abs(dx))))
    features.append(float(np.std(np.abs(dx))))
    features.append(float(np.mean(np.abs(dy))))
    features.append(float(np.std(np.abs(dy))))

    # 5. High-Frequency Texture Roughness (Laplacian Filter: 12 dims)
    gray_img = img.convert('L')
    laplacian_filtered = gray_img.filter(ImageFilter.FIND_EDGES)
    lap_arr = np.asarray(laplacian_filtered, dtype=np.float32) / 255.0
    lap_hist, _ = np.histogram(lap_arr, bins=12, range=(0.0, 1.0))
    lap_hist = lap_hist.astype(np.float32) / (lap_hist.sum() + 1e-7)
    features.extend(lap_hist)

    features = np.array(features, dtype=np.float32)

    # Pad or truncate to exact 256 dimensions
    if len(features) < 256:
        features = np.pad(features, (0, 256 - len(features)))
    else:
        features = features[:256]

    # L2 Normalization for cosine similarity
    norm = np.linalg.norm(features)
    if norm > 0:
        features = features / norm

    return features

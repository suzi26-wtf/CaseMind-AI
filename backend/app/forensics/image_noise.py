from pathlib import Path
from typing import Dict, Any
import numpy as np
from PIL import Image, ImageFilter, ImageOps
from app.core.config import settings


def analyze_image_noise(
    image_path: str,
    output_dir: str = "",
) -> Dict[str, Any]:
    """
    Computes High-Pass Noise Residuals and Noise Variance Mapping.
    Pasted objects usually contain different sensor noise footprints.
    """
    if not output_dir:
        output_dir = str(settings.STORAGE_DIR / "noise")
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    input_path = Path(image_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Image not found at {image_path}")

    # Load grayscale image
    img = Image.open(input_path).convert("L")
    img_array = np.array(img, dtype=np.float32)

    # Apply 3x3 median filter to estimate underlying smooth signal
    smoothed = img.filter(ImageFilter.MedianFilter(size=3))
    smoothed_array = np.array(smoothed, dtype=np.float32)

    # Compute high-frequency noise residual (Image - Smoothed)
    noise_residual = np.abs(img_array - smoothed_array)

    # Normalize noise residual for visualization
    noise_norm = (noise_residual - np.min(noise_residual)) / (np.max(noise_residual) - np.min(noise_residual) + 1e-5)
    noise_viz = (noise_norm * 255.0).astype(np.uint8)
    
    # Save noise residual map
    noise_img = Image.fromarray(noise_viz)
    out_filename = f"noise_{input_path.stem}.png"
    out_path = Path(output_dir) / out_filename
    noise_img.save(out_path)

    # Compute variance statistics across quadrants
    h, w = img_array.shape
    h_mid, w_mid = h // 2, w // 2
    quadrants = [
        noise_residual[0:h_mid, 0:w_mid],
        noise_residual[0:h_mid, w_mid:w],
        noise_residual[h_mid:h, 0:w_mid],
        noise_residual[h_mid:h, w_mid:w],
    ]
    quad_vars = [float(np.var(q)) for q in quadrants if q.size > 0]
    overall_var = float(np.var(noise_residual))
    quad_ratio = max(quad_vars) / (min(quad_vars) + 1e-5) if quad_vars else 1.0

    is_spliced = quad_ratio > 3.4
    splice_confidence = min(0.92, round(max(0.05, (quad_ratio - 1.0) / 4.0), 2))

    if is_spliced:
        verdict = f"ANOMALOUS NOISE PATTERN: High sensor noise variance asymmetry between image quadrants (Ratio: {quad_ratio:.2f}x). Consistent with composite insertion or regional filtering."
    else:
        verdict = "Noise distribution appears spatially consistent across all evaluated quadrants. No sensor pattern discrepancies observed."

    return {
        "noise_map_path": str(out_path),
        "noise_filename": out_filename,
        "variance_score": round(overall_var, 3),
        "quadrant_variance_ratio": round(quad_ratio, 2),
        "high_pass_residual": round(float(np.mean(noise_residual)), 2),
        "is_spliced": is_spliced,
        "splice_confidence": splice_confidence,
        "verdict": verdict,
    }

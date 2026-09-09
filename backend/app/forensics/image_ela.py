import io
import os
from pathlib import Path
from typing import Dict, Any, Tuple
import numpy as np
from PIL import Image, ImageEnhance, ImageChops
from app.core.config import settings


def generate_error_level_analysis(
    image_path: str,
    output_dir: str = "",
    resave_quality: int = 90,
    scale_factor: int = 15,
) -> Dict[str, Any]:
    """
    Performs Error Level Analysis (ELA) on an image.
    ELA highlights differences in JPEG compression levels across an image.
    Modified/spliced areas typically display significantly higher error levels.
    """
    if not output_dir:
        output_dir = str(settings.STORAGE_DIR / "ela")
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    input_path = Path(image_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Image not found at {image_path}")

    # Open image and convert to RGB
    original = Image.open(input_path).convert("RGB")
    width, height = original.size

    # Save to memory buffer at specific quality
    buffer = io.BytesIO()
    original.save(buffer, "JPEG", quality=resave_quality)
    buffer.seek(0)
    resaved = Image.open(buffer)

    # Compute difference
    ela_image = ImageChops.difference(original, resaved)

    # Calculate statistics from difference
    extrema = ela_image.getextrema()
    max_diff = max([ex[1] for ex in extrema])
    if max_diff == 0:
        max_diff = 1
    
    # Scale difference for visual enhancement
    scale = 255.0 / max_diff if max_diff > 0 else 1.0
    scale = min(scale, float(scale_factor))
    ela_image = ImageEnhance.Brightness(ela_image).enhance(scale)

    # Generate output filename and save
    out_filename = f"ela_{input_path.stem}_{resave_quality}.jpg"
    out_path = Path(output_dir) / out_filename
    ela_image.save(out_path, "JPEG", quality=95)

    # Convert difference to numpy to compute variance and tamper probability
    diff_array = np.array(ImageChops.difference(original, resaved), dtype=np.float32)
    mean_error = float(np.mean(diff_array))
    max_error = float(np.max(diff_array))
    std_error = float(np.std(diff_array))

    # Anomaly heuristic: high standard deviation in error rates across regions
    # Split into 4x4 grid and measure variance across blocks
    h_step, w_step = max(1, height // 4), max(1, width // 4)
    block_means = []
    for y in range(0, height, h_step):
        for x in range(0, width, w_step):
            block = diff_array[y : y + h_step, x : x + w_step]
            if block.size > 0:
                block_means.append(np.mean(block))

    block_variance = float(np.std(block_means)) if block_means else 0.0
    
    # Calculate tamper probability heuristic
    tamper_prob = min(1.0, max(0.02, (block_variance / 8.0) * 0.7 + (max_error / 80.0) * 0.3))
    anomaly_detected = tamper_prob > 0.48

    # Detect localized high-discrepancy regions
    high_diff_mask = diff_array > (mean_error + 2.5 * std_error)
    detected_regions_count = int(np.sum(high_diff_mask) // 64)

    if anomaly_detected:
        verdict = (
            f"ELEVATED ERROR: Localized compression error discrepancies observed in {detected_regions_count} regional sector(s) "
            f"(Max Error: {max_error:.1f}, Block Variance: {block_variance:.2f}). Further micro-inspection recommended."
        )
    else:
        verdict = "No obvious JPEG recompression inconsistencies detected across the evaluated quality scales."

    disclaimer = "This analysis indicates consistent compression characteristics across the frame; it is NOT proof of authenticity."

    return {
        "ela_image_path": str(out_path),
        "ela_filename": out_filename,
        "resave_quality": resave_quality,
        "difference_scale": scale_factor,
        "mean_error": round(mean_error, 2),
        "max_error": round(max_error, 2),
        "std_error": round(std_error, 2),
        "block_variance": round(block_variance, 2),
        "detected_regions_count": detected_regions_count,
        "anomaly_detected": anomaly_detected,
        "tamper_probability": round(tamper_prob, 2),
        "verdict": verdict,
        "disclaimer": disclaimer,
    }

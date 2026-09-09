import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from PIL import Image, ExifTags


def _convert_dms_to_dd(dms: Any, ref: str) -> Optional[float]:
    """Converts degrees, minutes, seconds tuple or rational values to decimal degrees."""
    try:
        if isinstance(dms, (tuple, list)) and len(dms) >= 3:
            degrees = float(dms[0])
            minutes = float(dms[1])
            seconds = float(dms[2])
            dd = degrees + (minutes / 60.0) + (seconds / 3600.0)
            if ref in ["S", "W"]:
                dd = -dd
            return round(dd, 6)
        return None
    except Exception:
        return None


def extract_deep_exif(image_path: str) -> Dict[str, Any]:
    """
    Extracts deep EXIF, camera hardware info, software signatures, and GPS coordinates.
    """
    input_path = Path(image_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Image not found at {image_path}")

    img = Image.open(input_path)
    exif_raw = img.getexif()

    metadata: Dict[str, Any] = {
        "has_exif": False,
        "missing_reasons": [],
        "camera_make": None,
        "camera_model": None,
        "lens_model": None,
        "software": None,
        "original_datetime": None,
        "iso": None,
        "focal_length": None,
        "exposure_time": None,
        "f_number": None,
        "gps": {
            "latitude": None,
            "longitude": None,
            "altitude": None,
            "address_resolved": None,
            "status": "Not Present / No Geotagging",
        },
        "raw_tags": {},
        "editing_software_detected": False,
        "possible_software_signature": None,
    }

    if not exif_raw or len(exif_raw) == 0:
        metadata["has_exif"] = False
        metadata["missing_reasons"] = [
            "Captured as a screen grab / screenshot",
            "Metadata stripped by messaging/social platform (e.g. WhatsApp, Discord, Instagram)",
            "Exported using 'Save for Web' without embedded metadata",
            "Synthetically generated without camera sensor hardware",
        ]
        return metadata

    metadata["has_exif"] = True

    # Decode standard EXIF tags
    tag_map = {v: k for k, v in ExifTags.TAGS.items()}
    
    # Process primary EXIF
    for tag_id, value in exif_raw.items():
        tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
        
        # Handle string serialization
        try:
            if isinstance(value, bytes):
                value_str = value.decode("utf-8", errors="ignore").strip("\x00 ")
            else:
                value_str = str(value)
        except Exception:
            value_str = str(value)

        metadata["raw_tags"][tag_name] = value_str

        if tag_name == "Make":
            metadata["camera_make"] = value_str
        elif tag_name == "Model":
            metadata["camera_model"] = value_str
        elif tag_name == "Software":
            metadata["software"] = value_str
        elif tag_name in ["DateTime", "DateTimeOriginal"]:
            try:
                dt = datetime.strptime(value_str, "%Y:%m:%d %H:%M:%S")
                metadata["original_datetime"] = dt.isoformat()
            except Exception:
                metadata["original_datetime"] = value_str

    # Process IFD extension tags (GPS, ExifIFD)
    try:
        exif_ifd = exif_raw.get_ifd(ExifTags.IFD.Exif)
        for tag_id, value in exif_ifd.items():
            tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
            if tag_name == "ISOSpeedRatings":
                metadata["iso"] = int(value) if isinstance(value, int) else None
            elif tag_name == "FocalLength":
                metadata["focal_length"] = f"{float(value)}mm"
            elif tag_name == "ExposureTime":
                metadata["exposure_time"] = f"{value}s"
            elif tag_name == "FNumber":
                metadata["f_number"] = f"f/{float(value)}"
            elif tag_name == "LensModel":
                metadata["lens_model"] = str(value)
    except Exception:
        pass

    # Process GPS IFD
    try:
        gps_ifd = exif_raw.get_ifd(ExifTags.IFD.GPSInfo)
        if gps_ifd:
            gps_tags = {}
            for t_id, val in gps_ifd.items():
                gps_tag_name = ExifTags.GPSTAGS.get(t_id, str(t_id))
                gps_tags[gps_tag_name] = val
            
            lat_ref = gps_tags.get("GPSLatitudeRef", "N")
            lat_raw = gps_tags.get("GPSLatitude")
            lon_ref = gps_tags.get("GPSLongitudeRef", "E")
            lon_raw = gps_tags.get("GPSLongitude")
            alt_raw = gps_tags.get("GPSAltitude")

            lat = _convert_dms_to_dd(lat_raw, lat_ref)
            lon = _convert_dms_to_dd(lon_raw, lon_ref)
            alt = float(alt_raw) if alt_raw is not None else None

            metadata["gps"]["latitude"] = lat
            metadata["gps"]["longitude"] = lon
            metadata["gps"]["altitude"] = alt
            
            if lat and lon:
                metadata["gps"]["address_resolved"] = f"Coordinates: {lat}° N, {lon}° E"
    except Exception:
        pass

    # Check for known editing software signatures
    known_editors = [
        "Photoshop",
        "GIMP",
        "Lightroom",
        "Canva",
        "Midjourney",
        "Stable Diffusion",
        "DALL-E",
        "Pixelmator",
        "Snapseed",
        "Affinity",
    ]
    sw = metadata.get("software") or ""
    for editor in known_editors:
        if editor.lower() in sw.lower():
            metadata["editing_software_detected"] = True
            metadata["possible_software_signature"] = editor
            break

    return metadata

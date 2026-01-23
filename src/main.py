import sys
import argparse
from pathlib import Path
from typing import List, Tuple, Optional

# Add src to python path if not installed as package
sys.path.append(str(Path(__file__).parent.parent))

from src.utils.grid import generate_grids
from src.utils.logger import setup_logging
from PIL import Image, UnidentifiedImageError

# Configure logging
logger = setup_logging(log_level="INFO", log_file=Path("logs/grid_merger.log"))

# Security constants
MAX_FILES = 1000
MAX_TOTAL_SIZE_MB = 500
MAX_PROCESSING_TIME_SECONDS = 300

def validate_path(path: Path, base_dir: Optional[Path] = None, must_exist: bool = True) -> Path:
    """Validate and resolve a path to prevent directory traversal."""
    if base_dir is None:
        base_dir = Path.cwd()
    
    resolved_path = path.resolve()
    resolved_base = base_dir.resolve()
    
    try:
        resolved_path.relative_to(resolved_base)
    except ValueError:
        raise ValueError(f"Path '{resolved_path}' is outside allowed directory '{resolved_base}'")
    
    if must_exist and not resolved_path.exists():
        raise ValueError(f"Path '{resolved_path}' does not exist")
    
    return resolved_path

def validate_image_file(path: Path) -> bool:
    """Validate that a file is actually a valid image."""
    valid_extensions = {".png", ".jpg", ".jpeg", ".webp"}
    if path.suffix.lower() not in valid_extensions:
        return False
    
    if path.is_symlink():
        logger.warning(f"Skipping symlink {path}")
        return False
    
    try:
        with Image.open(path) as img:
            img.verify()
        
        with Image.open(path) as img:
            img.load()
        
        return True
    except (IOError, OSError, UnidentifiedImageError, Image.DecompressionBombError):
        return False

def validate_image_batch(image_paths: List[Path]) -> List[Path]:
    """Validate a batch of images against resource limits."""
    if len(image_paths) > MAX_FILES:
        raise ValueError(f"Too many files: {len(image_paths)} > {MAX_FILES} limit")
    
    total_size = 0
    validated = []
    
    for path in image_paths:
        file_size = path.stat().st_size
        total_size += file_size
        
        if total_size > MAX_TOTAL_SIZE_MB * 1024 * 1024:
            raise ValueError(f"Total file size exceeds {MAX_TOTAL_SIZE_MB}MB limit")
        
        try:
            with Image.open(path) as img:
                pixels = img.width * img.height
                if pixels > 50000000:
                    logger.warning(f"Skipping {path.name} - too large ({pixels} pixels)")
                    continue
                validated.append(path)
        except Exception as e:
            logger.warning(f"Skipping {path.name} - {e}")
            continue
    
    return validated

def parse_grid_arg(arg: str) -> Tuple[int, int, int]:
    """Parses grid argument with validation."""
    arg = arg.lower().strip()
    
    if arg == "auto":
        return 3, 3, 0
    
    if "x" in arg:
        parts = arg.split("x")
        if len(parts) != 2:
            raise ValueError(f"Invalid grid format: '{arg}'. Expected 'NxM'")
        
        try:
            r, c = int(parts[0]), int(parts[1])
            
            if r < 1 or c < 1:
                raise ValueError(f"Grid dimensions must be positive: got {r}x{c}")
            if r > 20 or c > 20:
                raise ValueError(f"Grid dimensions too large: {r}x{c}. Max 20x20")
                
            return r, c, 0
        except ValueError as e:
            raise ValueError(f"Invalid grid format '{arg}': {e}")
            
    try:
        val = int(arg)
        if val < 1:
            raise ValueError(f"Target count must be positive: got {val}")
        if val > 100:
            raise ValueError(f"Target count too large: {val}. Max 100")
        return 0, 0, val
    except ValueError as e:
        raise ValueError(f"Invalid grid format '{arg}': {e}")

def validate_positive_int(value: str) -> int:
    """Validate that a string is a positive integer within bounds."""
    try:
        val = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' is not a valid integer")
    
    if val < 0:
        raise argparse.ArgumentTypeError(f"'{value}' must be non-negative")
    if val > 500:
        raise argparse.ArgumentTypeError(f"'{value}' exceeds maximum padding of 500")
    
    return val

def main():
    parser = argparse.ArgumentParser(description="Merge images into grids.")
    parser.add_argument("--input", "-i", type=Path, default=Path("input"), help="Input directory containing images.")
    parser.add_argument("--output", "-o", type=Path, default=Path("output"), help="Output directory for generated grids.")
    
    # V2 Args
    parser.add_argument("--grid", "-g", type=str, default="3x3", help="Grid layout ('3x3', '4x5') OR images per page ('10'). Default '3x3'.")
    parser.add_argument("--size", "-s", type=str, default="square", choices=["square", "a4"], help="Output image size: 'square' or 'a4'.")
    parser.add_argument("--padding", "-p", type=int, default=0, help="Padding between images in pixels. Default 0.")
    parser.add_argument("--bg", "-b", type=str, default="white", choices=["white", "transparent"], help="Background color.")
    parser.add_argument("--format", "-f", type=str, default="png", choices=["png", "pdf"], help="Output format: 'png' (multiple files) or 'pdf' (single file). Default 'png'.")
    parser.add_argument("--pdf-orientation", type=str, default="portrait", choices=["portrait", "landscape"], help="PDF page orientation for A4 size: 'portrait' or 'landscape'. Default 'portrait'. Only affects PDF output.")
    
    args = parser.parse_args()
    
    try:
        input_dir = validate_path(args.input, must_exist=True)
        output_dir = validate_path(args.output, must_exist=False)
    except ValueError as e:
        logger.error(f"Path validation error: {e}")
        print(f"Error: {e}")
        sys.exit(1)
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Input directory: {input_dir}")
    logger.info(f"Output directory: {output_dir}")
    
    all_images = []
    for p in input_dir.iterdir():
        if p.is_file() and validate_image_file(p):
            all_images.append(p)
    
    if not all_images:
        logger.warning(f"No valid images found in '{input_dir}'.")
        print(f"No images found in '{input_dir}'.")
        return
    
    try:
        images = validate_image_batch(all_images)
    except ValueError as e:
        logger.error(f"Batch validation error: {e}")
        print(f"Error: {e}")
        sys.exit(1)
    
    logger.info(f"Found {len(images)} valid images after validation.")
    print(f"Found {len(images)} images. Processing...")
    
    images.sort(key=lambda x: x.name.lower())
    
    rows, cols, target = parse_grid_arg(args.grid)
    
    logger.info(f"Grid configuration: {args.grid}, size={args.size}, padding={args.padding}, bg={args.bg}")
    
    generated = generate_grids(
        image_paths=images,
        output_dir=output_dir,
        rows=rows,
        cols=cols,
        target_per_page=target,
        output_size=args.size,
        padding=args.padding,
        bg_color_str=args.bg,
        output_format=args.format,
        pdf_orientation=args.pdf_orientation
    )
    
    logger.info(f"Successfully created {len(generated)} grid files in '{output_dir}'.")
    print(f"Successfully created {len(generated)} grid files in '{output_dir}'.")

if __name__ == "__main__":
    main()

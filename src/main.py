import sys
import argparse
from pathlib import Path
from typing import List

# Add src to python path if not installed as package
sys.path.append(str(Path(__file__).parent.parent))

from src.utils.grid import generate_grids

def main():
    parser = argparse.ArgumentParser(description="Merge images into grids.")
    parser.add_argument("--input", "-i", type=Path, default=Path("input"), help="Input directory containing images.")
    parser.add_argument("--output", "-o", type=Path, default=Path("output"), help="Output directory for generated grids.")
    parser.add_argument("--grid-size", "-g", type=int, default=3, help="Grid size (N x N). Default 3.")
    
    args = parser.parse_args()
    
    input_dir: Path = args.input
    output_dir: Path = args.output
    
    if not input_dir.exists():
        print(f"Error: Input directory '{input_dir}' does not exist.")
        return
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Get all images
    valid_extensions = {".png", ".jpg", ".jpeg", ".webp"}
    images: List[Path] = [
        p for p in input_dir.iterdir() 
        if p.is_file() and p.suffix.lower() in valid_extensions
    ]
    
    if not images:
        print(f"No images found in '{input_dir}'.")
        return
        
    print(f"Found {len(images)} images. Processing...")
    
    # Sort images to ensure deterministic order (optional but good)
    images.sort(key=lambda x: x.name)
    
    generated = generate_grids(
        image_paths=images,
        output_dir=output_dir,
        grid_n=args.grid_size
    )
    
    print(f"Successfully created {len(generated)} grid files in '{output_dir}'.")

if __name__ == "__main__":
    main()

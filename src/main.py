import sys
import argparse
from pathlib import Path
from typing import List, Tuple

# Add src to python path if not installed as package
sys.path.append(str(Path(__file__).parent.parent))

from src.utils.grid import generate_grids

def parse_grid_arg(arg: str) -> Tuple[int, int, int]:
    """
    Parses grid argument.
    Formats:
      "3x3" -> rows=3, cols=3, target=0
      "10"  -> rows=0, cols=0, target=10 (auto)
      "auto"-> rows=3, cols=3, target=0 (default fallback)
    """
    arg = arg.lower().strip()
    if arg == "auto":
        # Default behavior: 3x3? Or fitting all images?
        # Prompt says "automatico com base na quantidade de imagems que eu quero na foto".
        # If user says "auto", maybe they didn't specify a count.
        # Let's assume default 3x3 if purely "auto".
        return 3, 3, 0
    
    if "x" in arg:
        try:
            r, c = map(int, arg.split("x"))
            return r, c, 0
        except ValueError:
            print(f"Invalid grid format '{arg}'. Using 3x3.")
            return 3, 3, 0
            
    try:
        val = int(arg)
        # Treated as target count
        return 0, 0, val
    except ValueError:
        print(f"Invalid grid format '{arg}'. Using 3x3.")
        return 3, 3, 0

def main():
    parser = argparse.ArgumentParser(description="Merge images into grids.")
    parser.add_argument("--input", "-i", type=Path, default=Path("input"), help="Input directory containing images.")
    parser.add_argument("--output", "-o", type=Path, default=Path("output"), help="Output directory for generated grids.")
    
    # V2 Args
    parser.add_argument("--grid", "-g", type=str, default="3x3", help="Grid layout ('3x3', '4x5') OR images per page ('10'). Default '3x3'.")
    parser.add_argument("--size", "-s", type=str, default="square", choices=["square", "a4"], help="Output image size: 'square' or 'a4'.")
    parser.add_argument("--padding", "-p", type=int, default=0, help="Padding between images in pixels. Default 0.")
    parser.add_argument("--bg", "-b", type=str, default="white", choices=["white", "transparent"], help="Background color.")
    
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
    
    # Sort
    images.sort(key=lambda x: x.name)
    
    # Parse Grid
    rows, cols, target = parse_grid_arg(args.grid)
    
    generated = generate_grids(
        image_paths=images,
        output_dir=output_dir,
        rows=rows,
        cols=cols,
        target_per_page=target,
        output_size=args.size,
        padding=args.padding,
        bg_color_str=args.bg
    )
    
    print(f"Successfully created {len(generated)} grid files in '{output_dir}'.")

if __name__ == "__main__":
    main()

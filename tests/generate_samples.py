from PIL import Image, ImageDraw
import random
from pathlib import Path

def create_dummy_image(path: Path, width: int, height: int, color: str):
    img = Image.new("RGB", (width, height), color)
    draw = ImageDraw.Draw(img)
    draw.text((10, 10), f"{width}x{height}", fill="black")
    img.save(path)

def main():
    input_dir = Path("input")
    input_dir.mkdir(exist_ok=True)
    
    # Clear existing
    for f in input_dir.iterdir():
        if f.is_file():
            f.unlink()

    # Create 13 images as requested in prompt example
    # Some normal, some wide, some tall
    
    # 1. Normal (Squareish)
    create_dummy_image(input_dir / "img_01.jpg", 800, 800, "red")
    create_dummy_image(input_dir / "img_02.jpg", 900, 800, "green")
    create_dummy_image(input_dir / "img_03.jpg", 800, 900, "blue")
    
    # 2. Wide (Should take 2 slots)
    # Ratio > 1.5
    create_dummy_image(input_dir / "img_04_wide.jpg", 1600, 800, "yellow") # Ratio 2.0
    
    # 3. More normal
    create_dummy_image(input_dir / "img_05.jpg", 800, 800, "orange")
    create_dummy_image(input_dir / "img_06.jpg", 800, 800, "purple")
    create_dummy_image(input_dir / "img_07.jpg", 800, 800, "pink")
    create_dummy_image(input_dir / "img_08.jpg", 800, 800, "cyan")
    create_dummy_image(input_dir / "img_09.jpg", 800, 800, "magenta")
    
    # 4. Another wide one
    create_dummy_image(input_dir / "img_10_wide.jpg", 1800, 600, "lime") # Ratio 3.0
    
    # 5. Rest normal
    create_dummy_image(input_dir / "img_11.jpg", 800, 800, "brown")
    create_dummy_image(input_dir / "img_12.jpg", 800, 800, "gray")
    create_dummy_image(input_dir / "img_13.jpg", 800, 800, "white")
    
    print("Created 13 dummy images.")

if __name__ == "__main__":
    main()

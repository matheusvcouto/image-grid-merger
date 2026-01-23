from pathlib import Path
from typing import List, Tuple, Optional
from PIL import Image
import math
from reportlab.pdfgen import canvas

# Constants
A4_DIMENSIONS = (2480, 3508) # 300 DPI approx
SQUARE_DIMENSIONS = (3000, 3000)

def load_image(path: Path) -> Image.Image:
    """Loads an image from a path."""
    return Image.open(path)

def calculate_optimal_grid(n: int, container_aspect: float = 1.0) -> Tuple[int, int]:
    """
    Calculates rows and cols for N images to fit in a container.
    Simple heuristic: try to make cells roughly square or fit container.
    """
    if n == 0: return 1, 1
    
    # Start with sqrt
    cols = math.ceil(math.sqrt(n * container_aspect))
    rows = math.ceil(n / cols)
    
    # Adjust if empty slots are too many?
    # For now, simple sqrt approach
    # If container is tall (Aspect < 1, like A4), we expect more rows than cols.
    
    if container_aspect < 1: # Tall
        rows = math.ceil(math.sqrt(n / container_aspect))
        cols = math.ceil(n / rows)
        
    return rows, cols

def process_image(
    img: Image.Image, 
    cell_w: int, 
    cell_h: int, 
    padding: int,
    bg_color: Tuple[int, int, int, int]
) -> Image.Image:
    """
    Resizes image to fit into (cell_w, cell_h) minus padding.
    """
    # Available space for image
    avail_w = max(1, cell_w - 2 * padding)
    avail_h = max(1, cell_h - 2 * padding)
    
    # Scale aspect
    img_ratio = img.width / img.height
    avail_ratio = avail_w / avail_h
    
    if img_ratio > avail_ratio:
        # Fit to width
        new_w = avail_w
        new_h = int(avail_w / img_ratio)
    else:
        # Fit to height
        new_h = avail_h
        new_w = int(avail_h * img_ratio)
        
    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # Create background cell
    # Note: If bg is transparent/white, the cell itself matches that.
    cell = Image.new("RGBA", (cell_w, cell_h), bg_color)
    
    # Center
    x = padding + (avail_w - new_w) // 2
    y = padding + (avail_h - new_h) // 2
    
    cell.paste(resized, (x, y))
    return cell

def is_wide_image(img: Image.Image, threshold_ratio: float = 1.5) -> bool:
    return (img.width / img.height) > threshold_ratio

def generate_grids(
    image_paths: List[Path],
    output_dir: Path,
    rows: int = 3,
    cols: int = 3,
    target_per_page: int = 0, # If > 0, overrides rows/cols calculation
    output_size: str = "square", # "square", "a4"
    padding: int = 0,
    bg_color_str: str = "white",
    output_format: str = "png",
    pdf_orientation: str = "portrait"
) -> List[Path]:
    
    # Resolve Colors
    if bg_color_str == "transparent":
        bg_color = (255, 255, 255, 0)
    else:
        bg_color = (255, 255, 255, 255) # White
        
    # Resolve Dimensions
    if output_size.lower() == "a4":
        if output_format == "pdf" and pdf_orientation == "landscape":
            canvas_w, canvas_h = A4_DIMENSIONS[1], A4_DIMENSIONS[0]  # Swap for landscape
        else:
            canvas_w, canvas_h = A4_DIMENSIONS
    else:
        canvas_w, canvas_h = SQUARE_DIMENSIONS
        
    canvas_aspect = canvas_w / canvas_h
        
    generated_files = []

    # Initialize PDF if needed
    pdf_canvas: Optional[canvas.Canvas] = None
    pdf_path = output_dir / "grids.pdf"
    if output_format == "pdf":
        page_size = (canvas_w, canvas_h)
        pdf_canvas = canvas.Canvas(str(pdf_path), pagesize=page_size)

    # Logic:
    # If target_per_page is set, we chunk images by that amount.
    # For each chunk, we calculate rows/cols.
    # If rows/cols are fixed, we just fill.
    
    current_idx = 0
    grid_count = 1
    
    while current_idx < len(image_paths):
        # Determine batch size
        if target_per_page > 0:
            # Calculate optimal Grid for THIS batch (or full batch size)
            # Actually, if we have 13 images and target=10.
            # Batch 1: 10 images. 
            # We calculate grid for 10.
            # Batch 2: 3 images.
            # Do we use same grid (10 slots) with empty space? Or fit to 3?
            # User probably wants consistent valid slots? 
            # "automatico com base na quantidade de imagems que eu quero na foto"
            # Implies strictly X images per photo. 
            # The last photo might have fewer.
            
            # Let's fix the grid dimensions based on target_per_page.
            g_rows, g_cols = calculate_optimal_grid(target_per_page, canvas_aspect)
        else:
            # Fixed grid
            g_rows, g_cols = rows, cols

            # NOTE: If we have wide images, batch size is not strictly valid because wide takes 2.
            # So we can't pre-slice the list easily.
            # We must fill until full.
            
        # Create Canvas
        grid_img = Image.new("RGBA", (canvas_w, canvas_h), bg_color)
        
        # Cell dimensions
        cell_w = canvas_w // g_cols
        cell_h = canvas_h // g_rows
        
        # Fill logic
        slots = g_rows * g_cols
        layout_map = [False] * slots
        
        # We process until grid is full OR no more images
        
        temp_idx = current_idx
        
        for slot_i in range(slots):
            if layout_map[slot_i]: continue
            if temp_idx >= len(image_paths): break
            
            p = image_paths[temp_idx]
            try:
                img = load_image(p)
            except Exception:
                temp_idx += 1
                continue
                
            r = slot_i // g_cols
            c = slot_i % g_cols
            
            # Wide logic
            wide = is_wide_image(img)
            
            if wide:
                # Check fit
                if c + 1 >= g_cols:
                    # End of row, can't fit. Skip slot.
                    continue
                if layout_map[slot_i + 1]:
                    # Next slot occupied?
                    continue
                
                # Fit across 2 slots
                # Total width = 2*cell_w. Height = cell_h.
                # We treat it as one large cell.
                # NOTE: Padding logic applies to the merged cell? Yes.
                
                # Check if we should allow spanning? 
                # If target_per_page was used, maybe user expects exactly X images?
                # If wide takes 2 slots, we end up with X-1 images.
                # "contabilizar como 2".
                # OK, so it counts as 2 slots.
                
                merged_w = cell_w * 2
                merged_h = cell_h
                
                processed = process_image(img, merged_w, merged_h, padding, bg_color)
                
                x = c * cell_w
                y = r * cell_h
                grid_img.paste(processed, (x, y), mask=processed if processed.mode=="RGBA" else None)
                
                layout_map[slot_i] = True
                layout_map[slot_i+1] = True
                temp_idx += 1
                
            else:
                # Normal
                processed = process_image(img, cell_w, cell_h, padding, bg_color)
                x = c * cell_w
                y = r * cell_h
                grid_img.paste(processed, (x, y), mask=processed if processed.mode=="RGBA" else None)
                
                layout_map[slot_i] = True
                temp_idx += 1
        
        # Save
        if output_format == "png":
            out_name = f"grid_{grid_count:03d}.png"
            out_p = output_dir / out_name
            grid_img.save(out_p)
            generated_files.append(out_p)
            print(f"Generated {out_p} (Grid {g_rows}x{g_cols})")
        elif output_format == "pdf":
            assert pdf_canvas is not None
            # Save temp image and draw from file
            import tempfile
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                grid_img.save(tmp.name)
                pdf_canvas.drawImage(tmp.name, 0, 0, width=canvas_w, height=canvas_h)
                import os
                os.unlink(tmp.name)
            pdf_canvas.showPage()
            print(f"Added page {grid_count} to PDF (Grid {g_rows}x{g_cols})")
        
        # If we made ZERO progress (e.g. image too wide for grid 1x1?), force skip to avoid loop
        if temp_idx == current_idx:
            print(f"Warning: Could not fit image {image_paths[current_idx]} into grid. Skipping.")
            current_idx += 1
        else:
            current_idx = temp_idx
            
        grid_count += 1

    # Finalize PDF
    if pdf_canvas:
        pdf_canvas.save()
        generated_files.append(pdf_path)

    return generated_files

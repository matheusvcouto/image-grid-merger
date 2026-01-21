from pathlib import Path
from typing import List, Tuple, Optional
from PIL import Image

def load_image(path: Path) -> Image.Image:
    """Loads an image from a path."""
    return Image.open(path)

def process_image(img: Image.Image, cell_size: Tuple[int, int], background_color: Tuple[int, int, int, int] = (255, 255, 255, 255)) -> Image.Image:
    """
    Resizes an image to fit within the cell_size while preserving aspect ratio.
    The result is centered on a background of the specified color.
    """
    # Create the base background
    background = Image.new("RGBA", cell_size, background_color)
    
    # Calculate scale to fit
    img_ratio = img.width / img.height
    cell_wide, cell_high = cell_size
    cell_ratio = cell_wide / cell_high
    
    if img_ratio > cell_ratio:
        # Image is wider than cell (relative to aspect ratios)
        # Fit to width
        new_width = cell_wide
        new_height = int(cell_wide / img_ratio)
    else:
        # Image is taller than cell
        # Fit to height
        new_height = cell_high
        new_width = int(cell_high * img_ratio)
        
    resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Center the image
    x_offset = (cell_wide - new_width) // 2
    y_offset = (cell_high - new_height) // 2
    
    background.paste(resized_img, (x_offset, y_offset))
    return background

def is_wide_image(img: Image.Image, threshold_ratio: float = 1.5) -> bool:
    """Determines if an image should count as 'wide' (taking 2 slots)."""
    return (img.width / img.height) > threshold_ratio

def create_grid(
    images_paths: List[Path],
    output_path: Path,
    grid_size: int = 3, # 3x3
    cell_pixel_size: int = 1000,
    background_color: Tuple[int, int, int, int] = (255, 255, 255, 255)
) -> None:
    """
    Creates validation logic and draws the grid.
    Note: The actual orchestration of 'which images go into which grid file' 
    needs to happen before this function or be handled carefully here, 
    but for simplicity, this function assumes it receives a list of images 
    that SHOULD fit into one grid (or will be rendered until space runs out).
    
    However, the requirement says "if 13 images... output 2 images".
    So we ideally need a higher level function that chunks the images.
    
    Let's make this function specifically Render *one* grid file from a list of images.
    It returns the number of images consumed.
    """
    raise NotImplementedError("Use generate_grids_from_images instead.")

def generate_grids(
    image_paths: List[Path],
    output_dir: Path,
    grid_n: int = 3,
    cell_pixel_size: int = 1000
) -> List[Path]:
    """
    Takes a list of all images, chunks them into grids, and saves them.
    Handles 'wide' images taking 2 slots.
    """
    generated_files = []
    
    # Grid config
    slots_per_grid = grid_n * grid_n
    grid_width = grid_n * cell_pixel_size
    grid_height = grid_n * cell_pixel_size
    
    current_image_idx = 0
    grid_count = 1
    
    while current_image_idx < len(image_paths):
        # Create a new grid canvas
        grid_image = Image.new("RGBA", (grid_width, grid_height), (255, 255, 255, 0))
        
        # We need to fill 'slots_per_grid' slots.
        # Wide images take 2 slots.
        
        # We track current slot position (row, col)
        # 0,0  0,1  0,2
        # 1,0  1,1  1,2
        # ...
        
        slots_filled = 0
        grid_images_processed = 0 # Images put in THIS grid
        
        # We also need a way to track occupied slots if we want to get fancy with packing,
        # but the prompt implies simple sequential filling. 
        # "juntalas uma do lado da outra e abaixo da outra"
        
        # Let's use a linear slot index 0..(slots_per_grid-1)
        # Row = index // grid_n
        # Col = index % grid_n
        
        # NOTE: If we are at the end of a row (col == grid_n - 1) and have a wide image,
        # we can't fit it there if it needs 2 slots. 
        # Strategy: Skip the last slot? Or shrink it? 
        # Prompt says "nao deve desajustar a imagem".
        # Let's say we skip to the next row if it doesn't fit? 
        # "deve ter um modo de resolver ou contabilizar como 2"
        
        # Let's try to fit sequentially.
        
        layout_map = [False] * slots_per_grid # False = empty, True = filled
        
        # We iterate through slots, trying to fill them with the next available image
        # Actually better: iterate through images and try to place them in the first available slot.
        
        # Since we need to know WHICH images went into this grid to advance the main index properly,
        # let's iterate relative to current_image_idx.
        
        temp_idx = current_image_idx
        
        for slot_idx in range(slots_per_grid):
             # If this slot is already filled (e.g. by a previous wide image), skip it
            if layout_map[slot_idx]:
                continue
            
            if temp_idx >= len(image_paths):
                break
                
            img_path = image_paths[temp_idx]
            try:
                img = load_image(img_path)
            except Exception as e:
                print(f"Error loading {img_path}: {e}")
                temp_idx += 1
                continue

            row = slot_idx // grid_n
            col = slot_idx % grid_n
            
            is_wide = is_wide_image(img)
            
            # Check if it fits (wide needs 2 slots, checking boundary)
            if is_wide:
                # Needs this slot AND the next one to the right
                # Check if we are at the right edge
                if col + 1 >= grid_n:
                    # Cannot fit wide image at end of row.
                    # Option A: Leave this slot empty and try next row (next slot iteration will handle it)
                    # Option B: Force it in 1 slot (breaks requirement "contabilizar como 2")
                    # Option C: Move to next row immediately?
                    
                    # Implementation: Mark current slot as empty (skipped).
                    # But we are in a loop over slots. 
                    # If we skip this slot, we just 'continue'. Ideally we put a different image here?
                    # The prompt implies simple ordering "sequencial". Reordering might be confusing.
                    # Simple approach: Leave empty, try to place this same image in the next slot (which will be start of next row).
                    # BUT, "next slot" might be far away if we just 'continue'.
                    
                    # Let's just say: If it doesn't fit, we skip this slot (leave blank) 
                    # and TRY AGAIN with the SAME image at the next slot.
                    # So we do NOT increment temp_idx.
                    continue
                
                # Check if the next slot is available (not filled by some weird previous logic, unlikely here but good practice)
                if layout_map[slot_idx + 1]:
                    # Should not happen in sequential filling
                    continue
                
                # Verify we can fit it
                # Logic: Place image across slot_idx and slot_idx + 1
                
                # Dimensions for 2 slots
                # We want the image to span 2 cells width.
                # Total width = 2 * cell_pixel_size. Height = 1 * cell_pixel_size.
                
                # Render
                # We need to process the image to fit into (2*cell_size, cell_size)
                processed_img = process_image(img, (cell_pixel_size * 2, cell_pixel_size))
                
                x_pos = col * cell_pixel_size
                y_pos = row * cell_pixel_size
                
                grid_image.paste(processed_img, (x_pos, y_pos), mask=processed_img if processed_img.mode == "RGBA" else None)
                
                layout_map[slot_idx] = True
                layout_map[slot_idx + 1] = True
                temp_idx += 1
                
            else:
                # Normal image
                processed_img = process_image(img, (cell_pixel_size, cell_pixel_size))
                
                x_pos = col * cell_pixel_size
                y_pos = row * cell_pixel_size
                
                grid_image.paste(processed_img, (x_pos, y_pos), mask=processed_img if processed_img.mode == "RGBA" else None)
                
                layout_map[slot_idx] = True
                temp_idx += 1
        
        # Save grid
        output_filename = f"grid_{grid_count:03d}.png"
        save_path = output_dir / output_filename
        grid_image.save(save_path)
        generated_files.append(save_path)
        print(f"Generated {save_path} with {temp_idx - current_image_idx} images")
        
        current_image_idx = temp_idx
        grid_count += 1

    return generated_files

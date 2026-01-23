# AGENTS.md - Development Guide for Image Grid Merger

Sempre responda em portuges brasil

## Overview

This is a Python CLI application that merges multiple images into configurable grids. The project uses `uv` for dependency management and follows modern Python development practices with type hints, comprehensive logging, and security validations.

## Build/Lint/Test Commands

### Environment Setup

```bash
# Install uv (if not already installed)
pip install uv

# Sync dependencies and create virtual environment
uv sync

# Activate virtual environment (optional, uv run handles this)
source .venv/bin/activate
```

### Running the Application

```bash
# Basic usage with default 3x3 grid
uv run src/main.py

# Custom grid with A4 output and padding
uv run src/main.py --grid "4x5" --size a4 --padding 20 --bg white

# Target images per page (auto-calculates grid)
uv run src/main.py --grid 10 --size a4 --padding 20
```

### Testing

**Note:** Testing framework not yet fully configured. Add pytest to dependencies first:

```bash
uv add --dev pytest
```

Then run tests:

```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_grid.py

# Run single test function
uv run pytest tests/test_grid.py::test_calculate_optimal_grid -v

# Run with coverage
uv run pytest --cov=src --cov-report=html
```

### Linting & Code Quality

**Note:** Linting tools not yet configured. Recommended setup:

```bash
# Add development tools
uv add --dev ruff black mypy pre-commit

# Initialize pre-commit hooks
uv run pre-commit install
```

Then use:

```bash
# Format code
uv run black src/ tests/

# Lint code
uv run ruff check src/ tests/

# Type checking
uv run mypy src/

# Fix auto-fixable issues
uv run ruff check --fix src/ tests/

# Run all quality checks
uv run pre-commit run --all-files
```

### Building & Publishing

```bash
# Build package
uv build

# Publish to PyPI (requires credentials)
uv publish
```

## Code Style Guidelines

### General Principles

- **Type Safety First**: Use type hints for all function parameters and return values
- **Documentation**: Every function must have a comprehensive docstring
- **Security**: Validate all inputs, especially file paths and image data
- **Logging**: Use structured logging instead of print statements
- **Error Handling**: Fail fast with clear error messages

### Imports Organization

```python
# Standard library imports (alphabetical)
import argparse
import logging
import sys
from pathlib import Path
from typing import List, Optional, Tuple

# Third-party imports (alphabetical)
from PIL import Image, ImageDraw

# Local imports (relative, alphabetical)
from src.utils.grid import generate_grids
from src.utils.logger import setup_logging
```

### Naming Conventions

- **Functions**: `snake_case` (e.g., `validate_image_file`, `process_image`)
- **Variables**: `snake_case` (e.g., `input_dir`, `bg_color`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `MAX_FILES`, `A4_DIMENSIONS`)
- **Classes**: `PascalCase` (e.g., `ImageProcessor`)
- **Modules**: `snake_case` (e.g., `grid.py`, `logger.py`)

### Type Hints

```python
# Use specific types, not generic
def process_image(
    img: Image.Image,
    cell_w: int,
    cell_h: int,
    padding: int,
    bg_color: Tuple[int, int, int, int]
) -> Image.Image:
    # Function body...

# Use Union for multiple possible types
def calculate_grid(n: int, aspect: float = 1.0) -> Tuple[int, int]:
    # Function body...

# Use Optional for nullable parameters
def setup_logging(log_file: Optional[Path] = None) -> logging.Logger:
    # Function body...
```

### Function Documentation

```python
def validate_image_file(path: Path) -> bool:
    """
    Validate that a file is actually a valid image.

    Performs multiple validation checks:
    - File extension validation
    - Symlink detection
    - PIL image verification
    - Memory safety checks

    Args:
        path: Path to the image file to validate

    Returns:
        True if the file is a valid image, False otherwise

    Raises:
        No exceptions raised - returns False for invalid files
    """
```

### Error Handling

```python
# Use specific exception types
try:
    with Image.open(path) as img:
        img.verify()
except (IOError, OSError, Image.DecompressionBombError) as e:
    logger.warning(f"Invalid image {path}: {e}")
    return False

# Validate inputs early
def process_batch(image_paths: List[Path]) -> List[Path]:
    if not image_paths:
        raise ValueError("No image paths provided")

    if len(image_paths) > MAX_FILES:
        raise ValueError(f"Too many files: {len(image_paths)} > {MAX_FILES}")

    # Continue processing...
```

### Logging

```python
# Configure logging at module level
logger = setup_logging(log_level="INFO", log_file=Path("logs/app.log"))

# Use appropriate log levels
logger.debug("Processing image dimensions: {}x{}", img.width, img.height)
logger.info("Found {} valid images", len(valid_images))
logger.warning("Skipping invalid image: {}", path.name)
logger.error("Failed to process batch: {}", str(e))
```

### Security Best Practices

```python
# Validate file paths to prevent directory traversal
def validate_path(path: Path, base_dir: Path) -> Path:
    resolved_path = path.resolve()
    resolved_base = base_dir.resolve()

    # Ensure path is within allowed directory
    try:
        resolved_path.relative_to(resolved_base)
    except ValueError:
        raise ValueError(f"Path outside allowed directory: {path}")

    return resolved_path

# Validate image content, not just extension
def is_valid_image(path: Path) -> bool:
    valid_extensions = {".png", ".jpg", ".jpeg", ".webp"}

    if path.suffix.lower() not in valid_extensions:
        return False

    # Check actual file content
    try:
        with Image.open(path) as img:
            img.verify()  # Check for corruption
        return True
    except Exception:
        return False
```

### Constants and Configuration

```python
# Group related constants together
# Image processing limits
MAX_IMAGE_WIDTH = 8000
MAX_IMAGE_HEIGHT = 8000
MAX_FILE_SIZE_MB = 50
MAX_PIXELS = 50_000_000  # 50 megapixels

# Output dimensions
A4_DIMENSIONS = (2480, 3508)  # 300 DPI
SQUARE_DIMENSIONS = (3000, 3000)

# Processing limits
MAX_FILES = 1000
MAX_TOTAL_SIZE_MB = 500
MAX_PROCESSING_TIME_SECONDS = 300
```

### File Structure

```
src/
├── main.py              # CLI entry point
└── utils/
    ├── grid.py          # Core grid generation logic
    └── logger.py        # Logging configuration

tests/
├── __init__.py
├── test_grid.py         # Unit tests for grid module
└── test_main.py         # Integration tests

input/                   # Input images directory
output/                  # Generated grids directory
logs/                    # Application logs
```

### Testing Guidelines

```python
# Use descriptive test names
def test_calculate_optimal_grid_square_container():
    """Test grid calculation for square container."""
    rows, cols = calculate_optimal_grid(9, 1.0)
    assert rows == 3
    assert cols == 3

def test_validate_image_file_invalid_extension():
    """Test validation rejects non-image files."""
    invalid_path = Path("test.txt")
    assert not validate_image_file(invalid_path)

# Use fixtures for common setup
@pytest.fixture
def sample_image(tmp_path):
    """Create a sample image for testing."""
    img_path = tmp_path / "test.jpg"
    img = Image.new("RGB", (100, 100), "red")
    img.save(img_path)
    return img_path
```

### Performance Considerations

- **Memory Management**: Always use context managers with PIL images
- **Batch Processing**: Process images in reasonable chunks
- **Resource Limits**: Validate file sizes and dimensions before processing
- **Efficient Algorithms**: Use appropriate resampling filters based on use case

### Git Workflow

- Use feature branches for new functionality
- Write clear commit messages
- Include tests with new features
- Run quality checks before committing

```bash
# Before committing
uv run black src/ tests/
uv run ruff check --fix src/ tests/
uv run mypy src/
uv run pytest

# Commit with conventional format
git commit -m "feat: add image validation with content checking

- Validate file extensions
- Verify image integrity with PIL
- Add size and dimension limits
- Include comprehensive error handling"
```

This guide ensures consistent, maintainable, and secure code across the project.

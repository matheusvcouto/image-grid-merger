import sys
import argparse
import zipfile
from pathlib import Path
from typing import List, Optional, Tuple

sys.path.append(str(Path(__file__).parent.parent))

from src.utils.logger import setup_logging

logger = setup_logging(log_level="INFO", log_file=Path("logs/grid_merger.log"))


def validate_path(
    path: Path, base_dir: Optional[Path] = None, must_exist: bool = True
) -> Path:
    """Validate and resolve a path to prevent directory traversal."""
    if base_dir is None:
        base_dir = Path.cwd()

    resolved_path = path.resolve()
    resolved_base = base_dir.resolve()

    try:
        resolved_path.relative_to(resolved_base)
    except ValueError:
        raise ValueError(
            f"Path '{resolved_path}' is outside allowed directory '{resolved_base}'"
        )

    if must_exist and not resolved_path.exists():
        raise ValueError(f"Path '{resolved_path}' does not exist")

    return resolved_path


def validate_input_directory(path: Path) -> Path:
    """Validate input directory exists and is readable."""
    resolved = validate_path(path, must_exist=True)

    if not resolved.is_dir():
        raise ValueError(f"Path '{resolved}' is not a directory")

    if not resolved.exists():
        raise ValueError(f"Input directory '{resolved}' does not exist")

    return resolved


def validate_output_path(path: Path) -> Path:
    """Validate output path has .zip extension."""
    if path.suffix.lower() != ".zip":
        raise ValueError(f"Output file must have .zip extension, got '{path.suffix}'")

    parent = path.parent
    if parent.exists() and not parent.is_dir():
        raise ValueError(f"Parent path '{parent}' exists but is not a directory")

    return path


def get_grid_files(
    input_dir: Path, pattern: str = "*.png", include_pdf: bool = False
) -> List[Path]:
    """Collect all matching image files from input directory."""
    patterns = [pattern]

    if include_pdf:
        patterns.append("*.pdf")

    files: List[Path] = []

    for p in patterns:
        files.extend(input_dir.glob(p))

    valid_files = []

    for f in files:
        if not f.is_file():
            continue

        try:
            validate_path(f, base_dir=input_dir.parent)
            valid_files.append(f)
        except ValueError:
            logger.warning(f"Skipping file outside allowed directory: {f}")
            continue

    return sorted(valid_files, key=lambda x: x.name.lower())


def create_zip_package(
    files: List[Path], output_path: Path, compression: int = zipfile.ZIP_STORED
) -> Tuple[int, int]:
    """Create ZIP package from list of files."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    total_size = 0

    with zipfile.ZipFile(
        output_path, "w", compression=compression, compresslevel=0
    ) as zipf:
        for f in files:
            try:
                arcname = f.name
                zipf.write(f, arcname)
                total_size += f.stat().st_size
                logger.debug(f"Added to ZIP: {arcname} ({f.stat().st_size:,} bytes)")
            except Exception as e:
                logger.error(f"Failed to add {f} to ZIP: {e}")
                raise

    return len(files), total_size


def show_dry_run(files: List[Path]) -> None:
    """Display what would be packaged in dry-run mode."""
    if not files:
        print("No files found to package.")
        return

    total_size = sum(f.stat().st_size for f in files)

    print(f"\n[DRY RUN] Would package {len(files)} files:")
    print(f"Total size: {total_size:,} bytes ({total_size / 1024 / 1024:.2f} MB)")
    print("\nFiles to include:")

    for i, f in enumerate(files, 1):
        size = f.stat().st_size
        print(f"  {i:2d}. {f.name} ({size:,} bytes)")


def main():
    parser = argparse.ArgumentParser(
        description="Package generated grids into a ZIP archive without quality loss."
    )

    parser.add_argument(
        "--input",
        "-i",
        type=Path,
        default=Path("output"),
        help="Input directory containing grid files. Default: 'output/'",
    )

    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=Path("grids.zip"),
        help="Output ZIP file path. Default: 'grids.zip'",
    )

    parser.add_argument(
        "--pattern",
        "-p",
        type=str,
        default="*.png",
        help="Glob pattern to match files (e.g., 'grid_*.png'). Default: '*.png'",
    )

    parser.add_argument(
        "--include-pdf",
        action="store_true",
        help="Include PDF files in addition to PNG files",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be packaged without creating ZIP",
    )

    args = parser.parse_args()

    try:
        input_dir = validate_input_directory(args.input)
        output_path = validate_output_path(args.output)

        logger.info(f"Input directory: {input_dir}")
        logger.info(f"Output path: {output_path}")
        logger.info(f"Pattern: {args.pattern}")
        logger.info(f"Include PDF: {args.include_pdf}")

        files = get_grid_files(input_dir, args.pattern, args.include_pdf)

        if not files:
            logger.warning(
                f"No files matching pattern '{args.pattern}' found in '{input_dir}'"
            )
            print(f"No files matching pattern '{args.pattern}' found in '{input_dir}'")
            return

        if args.dry_run:
            show_dry_run(files)
            return

        count, total_size = create_zip_package(files, output_path, zipfile.ZIP_STORED)

        logger.info(f"Successfully created ZIP: {output_path}")
        logger.info(f"Files packaged: {count}")
        logger.info(f"Total size: {total_size:,} bytes")

        print(f"\nSuccessfully created ZIP archive: {output_path}")
        print(f"Files packaged: {count}")
        print(f"Total size: {total_size:,} bytes ({total_size / 1024 / 1024:.2f} MB)")
        print("Compression: None (ZIP_STORED - no quality loss)")

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        print(f"Error: {e}")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"Unexpected error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())

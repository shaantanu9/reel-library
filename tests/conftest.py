"""Make the `store` fixture and helpers of test_reel_lib usable from the other test files."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

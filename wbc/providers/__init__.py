"""Static built-in provider selection."""
from . import go, rust

PROVIDERS = {"go": go, "rust": rust}

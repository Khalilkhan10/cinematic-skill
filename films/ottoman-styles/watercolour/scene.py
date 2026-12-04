"""The 30 s Ottoman story in the watercolour style: see ../strip.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from strip import build


def build_film(doc):
    return build(doc, 'watercolour')

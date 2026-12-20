import sys
from pathlib import Path

# Supaya `import pipeline` berjalan saat pytest dijalankan dari mana pun.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

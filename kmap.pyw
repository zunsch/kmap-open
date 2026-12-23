"""Double-click this file to open your map as a program (Python 3.10 or newer). See README, "As a program"."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kmap.launch import main
main(HERE)

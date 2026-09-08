import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))


print("Replay: re-run ask() with stored query+retrieval params to reproduce answer_id", sys.argv)

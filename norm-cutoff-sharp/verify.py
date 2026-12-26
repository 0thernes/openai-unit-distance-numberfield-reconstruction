import json
from pathlib import Path
rows = {"14^2":14**2,"6^3":6**3,"6^10":6**10,"4^13":4**13,"13*3":13*3,"2*20":2*20}
assert rows["14^2"] < rows["6^3"]
assert rows["6^10"] < rows["4^13"]
assert rows["13*3"] < rows["2*20"]
assert json.loads((Path(__file__).resolve().parent / "arithmetic.json").read_text()) == rows
print("three exact natural-number comparisons verified; not a proof of the geometric or analytic steps")

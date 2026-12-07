"""Cause-of-death codes shared by every model."""

BACKGROUND, PREDATION, FLOOD, DROUGHT, ASH, DISEASE = range(6)
CAUSE_NAMES = ("background", "predation", "flood", "drought", "ash", "disease")
N_CAUSES = len(CAUSE_NAMES)
CAUSE_CODES = {name: code for code, name in enumerate(CAUSE_NAMES)}

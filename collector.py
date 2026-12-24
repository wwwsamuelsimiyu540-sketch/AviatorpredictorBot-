import math

def validate_multiplier(value):
    value = float(value)
    if not math.isfinite(value) or value < 1:
        raise ValueError("Multiplier must be a finite number at least 1")
    return value

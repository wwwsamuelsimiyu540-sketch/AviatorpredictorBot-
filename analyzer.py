from statistics import mean, median

def analyze(values):
    values = [float(v) for v in values]
    if not values:
        return {"count": 0}
    return {"count": len(values), "average": round(mean(values), 2), "median": round(median(values), 2), "minimum": min(values), "maximum": max(values)}

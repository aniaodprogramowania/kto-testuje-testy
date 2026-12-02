def shipping_cost(weight_kg, is_premium):
    if weight_kg <= 0:
        raise ValueError("weight must be positive")
    if is_premium:
        return 0
    if weight_kg > 10:
        return 25
    return 10 + weight_kg * 1.5

def calculate_emi(p, rate, tenure):
    r = rate / (12 * 100)
    if r == 0:
        return p / tenure
    return p * r * ((1 + r) ** tenure) / (((1 + r) ** tenure) - 1)

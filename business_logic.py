import math

# Ingredient base consumption per cover (simplified)
# e.g., 0.5 lbs of protein per cover, 0.2 lbs of vegetables, etc.
INGREDIENT_RULES = {
    "proteins_lbs": 0.5,
    "vegetables_lbs": 0.2,
    "carbs_lbs": 0.3
}

def calculate_staff(predicted_covers: float) -> dict:
    """
    Rule-based staff calculation.
    e.g., 1 server per 10 covers, 1 chef per 15 covers.
    Always return at least 1 server and 1 chef if covers > 0.
    """
    covers = max(0, predicted_covers)
    if covers == 0:
        return {"servers": 0, "chefs": 0}
        
    servers = max(1, math.ceil(covers / 10.0))
    chefs = max(1, math.ceil(covers / 15.0))
    
    return {"servers": servers, "chefs": chefs}

def calculate_ingredients(predicted_covers: float) -> dict:
    """
    Rule-based ingredient calculation.
    """
    covers = max(0, predicted_covers)
    
    ingredients = {}
    for ingredient, amount_per_cover in INGREDIENT_RULES.items():
        ingredients[ingredient] = round(covers * amount_per_cover, 2)
        
    return ingredients

def calculate_soil_dryness(historical_data):
    # Start at a neutral mid-point soil moisture baseline
    moisture = 5.0 
    
    for day in historical_data:
        # Evapotranspiration approximation: Higher temp & solar radiation dries out soil
        evaporation = (day['max_temp'] * 0.03) + (day['solar'] * 0.05)
        # Rain replenishes it
        rain = day['precipitation'] * 2.0
        
        moisture = moisture + rain - evaporation
        # Clamp between 0 (fully saturated) and 10 (bone dry)
        moisture = max(0.0, min(moisture, 10.0))
        
    # Invert so 0 = Wet, 10 = Bone Dry
    dryness_index = 10.0 - moisture
    return round(dryness_index, 1)
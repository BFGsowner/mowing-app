def calculate_cut_height(soil_dryness, time_of_day, current_temp, cloud_cover, is_raining):
    # Base height for St. James cool-season grass
    base_height = 3.0
    warning_msg = None

    # Check for wet conditions first
    if is_raining:
        warning_msg = "WARNING: It is actively raining. Consider postponing your cut."
        base_height += 0.4  # Cut higher if you absolutely must cut wet grass to reduce clogs

    # Constraint 1: Heat or drought stress protection
    if soil_dryness > 7.0 or current_temp > 85.0:
        base_height += 0.6
        
    # Constraint 2: Intense midday sun exposure mitigation (11 AM to 4 PM)
    if 11 <= time_of_day <= 16 and cloud_cover < 20:
        base_height += 0.3

    # Clamp the height strictly between 2.5 and 4.5 inches
    final_height = max(2.5, min(base_height, 4.5))
    
    return round(final_height, 1), warning_msg

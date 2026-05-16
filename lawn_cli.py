from datetime import datetime
import sqlite3
import database
import weather_service
import soil_math
import mower_brain

def main():
    print("Gathering lawn data for St. James, MN...")
    
    # 1. Initialize DB
    database.init_database()
    
    # 2. Get Weather Data
    historical_weather, live_weather = weather_service.get_weather_data()
    
    # 3. Calculate Soil Dryness
    dryness = soil_math.calculate_soil_dryness(historical_weather)
    
    # 4. Determine Cutting Height
    target_height, warning = mower_brain.calculate_cut_height(
        soil_dryness=dryness,
        time_of_day=live_weather['time_of_day'],
        current_temp=live_weather['current_temp'],
        cloud_cover=live_weather['cloud_cover'],
        is_raining=live_weather['is_raining']
    )
    
    # 5. Log today's run to DB
    conn = sqlite3.connect('lawn_care_db.db')
    c = conn.cursor()
    c.execute(
        "INSERT OR REPLACE INTO weather_history (date, temperature, precipitation, solar_radiation, soil_dryness) VALUES (?, ?, ?, ?, ?)",
        (datetime.now().strftime("%Y-%m-%d"), live_weather['current_temp'], live_weather['forecast_24h_rain'], live_weather['cloud_cover'], dryness)
    )
    conn.commit()
    conn.close()
    
    # 6. Beautiful Terminal Output
    print("\n" + "="*40)
    print("       SMART LAWN CARE ADVISOR        ")
    print("="*40)
    print(f"Current Temp:   {live_weather['current_temp']}°F")
    print(f"Cloud Cover:    {live_weather['cloud_cover']}%")
    print(f"Soil Dryness:   {dryness}/10.0")
    print("-"*40)
    
    if warning:
        print(f"{warning}\n"+"-"*40)
        
    print(f"RECOMMENDED DECK HEIGHT: {target_height} INCHES")
    print("="*40)

if __name__ == "__main__":
    main()
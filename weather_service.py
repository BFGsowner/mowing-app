import requests
from datetime import datetime

def get_weather_data():
    lat, lon = 43.99, -94.62
    # Requesting historical daily totals and upcoming 36-hour metrics
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,cloud_cover,rain&hourly=temperature_2m,cloud_cover,rain&daily=temperature_2m_max,precipitation_sum,shortwave_radiation_sum&past_days=7&temperature_unit=fahrenheit"
    
    response = requests.get(url)
    if response.status_code != 200:
        raise Exception("Failed to fetch data from Open-Meteo API")
        
    data = response.json()
    
    # Parse Historical (Past 7 days)
    historical = []
    daily = data['daily']
    for i in range(7):
        historical.append({
            'date': daily['time'][i],
            'precipitation': daily['precipitation_sum'][i] or 0.0,
            'max_temp': daily['temperature_2m_max'][i],
            'solar': daily['shortwave_radiation_sum'][i] or 0.0
        })
        
    current = data['current']
    
    # Parse Hourly Forecast for next 36 hours
    hourly_forecast = []
    hourly = data['hourly']
    for i in range(36):
        hourly_forecast.append({
            'time': datetime.fromisoformat(hourly['time'][i]),
            'temp': hourly['temperature_2m'][i],
            'cloud_cover': hourly['cloud_cover'][i],
            'is_raining': hourly['rain'][i] > 0
        })
    
    current_and_forecast = {
        'current_temp': current['temperature_2m'],
        'cloud_cover': current['cloud_cover'],
        'is_raining': current['rain'] > 0,
        'hourly_forecast': hourly_forecast,
        'time_of_day': datetime.now().hour
    }
    
    return historical, current_and_forecast
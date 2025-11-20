import requests
import json
import matplotlib.pyplot as plt
from datetime import datetime
import os

# ---------------------------------------------------
# 1. Fetch Data From API
# ---------------------------------------------------
API = "https://api.open-meteo.com/v1/forecast?latitude=17.3850&longitude=78.4867&hourly=temperature_2m,relativehumidity_2m,windspeed_10m"

try:
    response = requests.get(API)
    response.raise_for_status()  # Check for successful request
    data = response.json()
    
    # Extract hourly values
    hours = data["hourly"]["time"]
    temps = data["hourly"]["temperature_2m"]
    humidity = data["hourly"]["relativehumidity_2m"]
    wind = data["hourly"]["windspeed_10m"]
    
    print(f"Successfully fetched {len(hours)} hours of weather data")
except requests.exceptions.RequestException as e:
    print(f"Error fetching data: {e}")
    exit(1)
except KeyError as e:
    print(f"Unexpected data format: Missing key {e}")
    exit(1)

# ---------------------------------------------------
# 2. Automation: Save Raw Data
# ---------------------------------------------------
# Create data directory if it doesn't exist
os.makedirs("data", exist_ok=True)

with open("data/weather_raw.json", "w") as f:
    json.dump(data, f, indent=4)
print("Raw data saved to data/weather_raw.json")

# ---------------------------------------------------
# 3. Clean & Process Data
# ---------------------------------------------------
clean_data = []
for i in range(len(hours)):
    # Convert time string to datetime object for better handling
    time_obj = datetime.fromisoformat(hours[i].replace("Z", "+00:00"))
    
    clean_data.append({
        "time": time_obj.strftime("%Y-%m-%d %H:%M"),  # Format time nicely
        "temperature": temps[i],
        "humidity": humidity[i],
        "wind_speed": wind[i]
    })

with open("data/weather_cleaned.json", "w") as f:
    json.dump(clean_data, f, indent=4)
print("Cleaned data saved to data/weather_cleaned.json")

# ---------------------------------------------------
# 4. Calculations
# ---------------------------------------------------
avg_temp = sum(temps) / len(temps)
avg_humidity = sum(humidity) / len(humidity)
max_temp = max(temps)
min_temp = min(temps)

print("\n----- Weather Summary -----")
print(f"Average Temperature: {round(avg_temp, 2)}°C")
print(f"Temperature Range: {round(min_temp, 2)}°C to {round(max_temp, 2)}°C")
print(f"Average Humidity: {round(avg_humidity, 2)}%")
print(f"Total Data Points: {len(clean_data)}")

# ---------------------------------------------------
# 5. Visualization
# ---------------------------------------------------
# Create visualization directory if it doesn't exist
os.makedirs("visualizations", exist_ok=True)

# Prepare time labels for better readability
time_labels = [datetime.fromisoformat(t.replace("Z", "+00:00")).strftime("%H:%M") for t in hours[:24]]

plt.figure(figsize=(12, 6))
plt.plot(time_labels, temps[:24], marker='o', linestyle='-', color='tab:red')
plt.title("24-Hour Temperature Trend")
plt.xlabel("Time")
plt.ylabel("Temperature (°C)")
plt.grid(True, linestyle='--', alpha=0.7)
plt.xticks(rotation=45)
plt.tight_layout()

# Save the plot
plt.savefig("visualizations/temperature_trend.png")
print("Temperature trend plot saved to visualizations/temperature_trend.png")
plt.show()
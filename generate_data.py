
import os
import numpy as np
import pandas as pd

np.random.seed(42)
os.makedirs("data", exist_ok=True)

carriers = pd.DataFrame({
    "carrier": ["BlueDart", "Delhivery", "DTDC", "Ecom Express", "XpressBees", "Gati"],
    "cost_per_km": [12.5, 10.8, 9.5, 8.8, 9.2, 11.5],
    "fixed_fee": [180, 150, 130, 120, 125, 160],
    "delay_probability": [0.10, 0.16, 0.20, 0.23, 0.19, 0.13],
    "transit_speed": [650, 600, 550, 520, 560, 620],
    "expedite_cost": [900, 750, 650, 600, 650, 800]
})

carriers.to_csv("data/carriers.csv", index=False)

regions = {
    "North": ["Delhi", "Jaipur", "Chandigarh", "Lucknow"],
    "South": ["Bengaluru", "Chennai", "Hyderabad", "Kochi"],
    "West": ["Mumbai", "Pune", "Ahmedabad", "Surat"],
    "East": ["Kolkata", "Patna", "Bhubaneswar", "Ranchi"],
    "Central": ["Bhopal", "Indore", "Nagpur", "Raipur"]
}

cities = [city for group in regions.values() for city in group]
records = []
start = pd.Timestamp("2026-08-20")

for i in range(1, 6001):
    origin, destination = np.random.choice(cities, 2, replace=False)
    region = next(r for r, places in regions.items() if origin in places)
    distance = int(np.random.randint(150, 1800))
    carrier = carriers.sample(1).iloc[0]
    shipment_date = start + pd.Timedelta(days=int(np.random.randint(0, 90)))
    transit_days = max(1, round(distance / carrier["transit_speed"] * 24))
    expected_date = shipment_date + pd.Timedelta(days=transit_days)
    delayed = np.random.random() < carrier["delay_probability"]
    delay_days = int(np.random.randint(1, 6)) if delayed else 0
    actual_date = expected_date + pd.Timedelta(days=delay_days)

    records.append({
        "shipment_id": f"SHP{i:05d}",
        "shipment_date": shipment_date,
        "origin": origin,
        "destination": destination,
        "region": region,
        "route": f"{origin} - {destination}",
        "distance_km": distance,
        "carrier": carrier["carrier"],
        "freight_cost": round(distance * carrier["cost_per_km"] + carrier["fixed_fee"], 2),
        "expected_delivery_date": expected_date,
        "actual_delivery_date": actual_date,
        "delivery_status": "Delayed" if delayed else "Delivered",
        "delay_days": delay_days
    })

shipments = pd.DataFrame(records)
shipments.to_csv("data/shipments.csv", index=False)

print("Dataset generated successfully!")
print("Shipments:", shipments.shape)
print("Carriers:", carriers.shape)
print(shipments.head())

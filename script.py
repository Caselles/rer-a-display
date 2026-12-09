import os
from pathlib import Path
import requests
from datetime import datetime, timezone

API_KEY = os.getenv("PRIM_API_KEY")
if not API_KEY:
    try:
        API_KEY = Path(__file__).with_name("prim_api_key.txt").read_text().strip()
    except FileNotFoundError:
        pass
    if not API_KEY:
        raise SystemExit("Put your PRIM API key in prim_api_key.txt or set PRIM_API_KEY.")

url = "https://prim.iledefrance-mobilites.fr/marketplace/stop-monitoring"

# StopArea Nanterre-Ville (obligatoire pour RER A depuis le 15 décembre)
params = {
    "MonitoringRef": "STIF:StopArea:SP:43171:"
}

headers = {
    "accept": "application/json",
    "apikey": API_KEY
}

# Quai correspondant au sens vers Paris
QUAY_VERS_PARIS = "STIF:StopPoint:Q:474048:"

response = requests.get(url, params=params, headers=headers, timeout=15)

if response.status_code != 200:
    raise SystemExit(f"PRIM returned HTTP {response.status_code}.")

data = response.json()

current_time = datetime.now(timezone.utc)

monitored_visits = (
    data
    .get("Siri", {})
    .get("ServiceDelivery", {})
    .get("StopMonitoringDelivery", [{}])[0]
    .get("MonitoredStopVisit", [])
)

trains = []
for visit in monitored_visits:
    journey = visit.get("MonitoredVehicleJourney", {})
    call = journey.get("MonitoredCall", {})

    arrival_time_str = call.get("ExpectedArrivalTime")
    if not arrival_time_str:
        continue

    arrival_time = datetime.fromisoformat(
        arrival_time_str.replace("Z", "+00:00")
    )

    minutes_until_arrival = int(
        (arrival_time - current_time).total_seconds() / 60
    )

    if minutes_until_arrival < 5:
        continue

    # Filtrage par quai vers Paris
    arrival_assignment = call.get("ArrivalStopAssignment")
    quay_ref = None
    if arrival_assignment:
        quay_ref = arrival_assignment.get("ExpectedQuayRef", {}).get("value")

    # Si le quai est connu et que ce n’est pas le bon sens, on ignore
    if quay_ref is not None and quay_ref != QUAY_VERS_PARIS:
        continue

    train_name = (
        journey
        .get("VehicleJourneyName", [{}])[0]
        .get("value", "N/A")
    )

    destination = (
        journey
        .get("DestinationName", [{}])[0]
        .get("value", "N/A")
    )

    trains.append((arrival_time, train_name, destination, arrival_time_str, minutes_until_arrival))

for _, train_name, destination, arrival_time_str, minutes_until_arrival in sorted(trains, key=lambda train: train[0]):
    print(f"Train Name: {train_name}")
    print(f"Destination: {destination}")
    print(f"Estimated Arrival Time (UTC): {arrival_time_str}")
    print(f"Minutes Until Arrival: {minutes_until_arrival} minutes")
    print("-" * 50)

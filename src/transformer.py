from datetime import datetime
import json

def transform_event(raw_body: str) -> dict:
    try:
        data = json.loads(raw_body)
    except json.JSONDecodeError:
        return None 


    result = {
        "id": data.get("id"),
        "mail": data.get("mail"),
        "name": f"{data.get('name', '')} {data.get('surname', '')}".strip()
    }

    trip = {}
    
    if "route" in data and len(data["route"]) > 0:
        first_leg = data["route"][0]
        last_leg = data["route"][-1]
        
        trip["departure"] = first_leg.get("from")
        trip["destination"] = last_leg.get("to")
        trip["start_date"] = datetime.strptime(first_leg["started_at"], "%m/%d/%Y %H:%M:%S").strftime("%Y-%m-%d %H:%M:%S")
        
        
    elif "locations" in data and len(data["locations"]) > 0:
        first_loc = data["locations"][0]
        last_loc = data["locations"][-1]
        
        trip["departure"] = first_loc.get("location")
        trip["destination"] = last_loc.get("location")
        trip["start_date"] = datetime.fromtimestamp(first_loc["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")
        trip["end_date"] = datetime.fromtimestamp(last_loc["timestamp"]).strftime("%Y-%m-%d %H:%M:%S")

    result["trip"] = trip
    return result
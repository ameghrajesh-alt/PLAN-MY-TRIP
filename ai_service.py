import os
import json
import requests
import random
import urllib.parse
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables
dotenv_path = os.path.join(os.path.dirname(__file__), "dotenv")
load_dotenv(dotenv_path=dotenv_path)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
UNSPLASH_ACCESS_KEY = os.environ.get("UNSPLASH_ACCESS_KEY")

def get_unsplash_photos(query, count=5):
    """Fetch photos from Unsplash based on a query."""
    if not UNSPLASH_ACCESS_KEY:
        return []
    
    encoded_query = urllib.parse.quote(query)
    url = f"https://api.unsplash.com/search/photos?query={encoded_query}&per_page={count}&client_id={UNSPLASH_ACCESS_KEY}"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return [
                {
                    "url": img["urls"]["regular"],
                    "alt": img["alt_description"] or query,
                    "photographer": img["user"]["name"]
                }
                for img in data.get("results", [])
            ]
    except Exception as e:
        print(f"[Unsplash] Error: {e}")
    return []

def get_procedural_fallback(destination, days, budget, origin="Unknown"):
    """A revamped procedural fallback with more variety."""
    activities = [
        {"act": "Historical Walking Tour", "loc": "Old Town Quarter", "desc": "Wall through the soul of the city, visiting centuries-old structures."},
        {"act": "Local Market Exploration", "loc": "Central Heritage Market", "desc": "Immerse yourself in local colors, smells, and traditional crafts."},
        {"act": "Panoramic Viewpoint", "loc": "Skyline Terrace", "desc": "Capture the best photos of the entire landscape from above."},
        {"act": "Culinary Workshop", "loc": "Traditional Kitchen Lab", "desc": "Learn to cook the most iconic dishes with local experts."},
        {"act": "Art District Visit", "loc": "Creative Alley", "desc": "Explore modern galleries and vibrant street art and installations."},
        {"act": "Nature Escape", "loc": "Botanical Zen Garden", "desc": "A peaceful retreat into local flora and quiet reflection."},
        {"act": "Hidden Gem Cafe", "loc": "Secret Garden Bistro", "desc": "Relax at a spot only locals know about for the best brew."},
        {"act": "Museum of Heritage", "loc": "National History Wing", "desc": "Deep dive into the artifacts that shaped this region's identity."}
    ]
    
    random.shuffle(activities)
    
    itinerary = []
    for d in range(1, days + 1):
        day_events = []
        # Take 2-3 unique activities per day
        daily_selection = activities[(d*2-2) % len(activities) : (d*2) % len(activities) or len(activities)]
        
        for i, item in enumerate(daily_selection):
            day_events.append({
                "time_window": "09:00 AM - 12:00 PM" if i == 0 else "02:00 PM - 05:00 PM",
                "activity": item["act"],
                "exact_landmark": f"{destination} {item['loc']}",
                "location_address": f"Near City Center, {destination}",
                "description": item["desc"],
                "historical_context": f"This location represents a vital part of {destination}'s culture, evolving over the last 150 years.",
                "is_must_see": i == 0,
                "entry_fee": "₹300 - ₹800",
                "transport_instructions": "Take a local rickshaw or the City Transit Line B",
                "google_maps": f"https://www.google.com/maps/search/{destination}+{item['act'].replace(' ', '+')}",
                "tip": "Keep some loose change for small vendors."
            })
            
        itinerary.append({
            "day": d,
            "title": f"The Spirit of {destination} - Day {d}",
            "events": day_events
        })

    return {
        "name": destination,
        "country": "Regional",
        "history": f"{destination} is a dynamic destination known for its unique blend of tradition and modernity, especially enticing for travelers from {origin}.",
        "ai_powered": False,
        "itinerary": itinerary,
        "hotels": [
            {
                "name": f"{destination} Heritage Stay",
                "rating": 4.7,
                "price_per_night": 6500,
                "amenities": ["Wifi", "Breakfast", "City View"],
                "image": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=500&q=60"
            }
        ],
        "flights": [
            {
                "airline": "Indigo/Air India",
                "route": f"{origin[:3].upper()} -> {destination[:3].upper()}",
                "price": 8500,
                "type": "Direct",
                "duration": "2h 15m"
            }
        ],
        "budget_estimate": {
            "total": days * 7500 + 8500,
            "breakdown": {
                "flight": 8500,
                "accommodation": days * 4000,
                "food": days * 1500,
                "transport": days * 1000,
                "activities": days * 1000
            }
        },
        "booking_links": {
            "hotel_booking": "https://www.booking.com",
            "flight_booking": "https://www.google.com/travel/flights",
            "uber_deep_link": "https://m.uber.com"
        }
    }

def get_trip_plan(destination, days, budget, origin="Unknown"):
    """Main function to get the trip plan using Gemini AI."""
    if not GEMINI_API_KEY:
        print("[AI] No API Key found, using fallback.")
        return get_procedural_fallback(destination, days, budget, origin)

    client = genai.Client(api_key=GEMINI_API_KEY)
    
    prompt = f"""
    Generate a detailed, premium trip plan for a traveler going from {origin} to {destination} for {days} days with a {budget} budget.
    Return ONLY a JSON object. 
    
    CRITICAL INSTRUCTIONS FOR VARIETY:
    1. STRICT NON-REPETITION: Do NOT repeat the same place, restaurant, or activity across different days. Every day must feel unique.
    2. DENSE ITINERARY: Each day MUST have at least 2 distinct events (Morning and Afternoon/Evening).
    3. GEOGRAPHIC FLOW: Group activities that are near each other on the same day to minimize travel time.
    4. ORIGIN CONTEXT: Since the traveler is coming from {origin}, tailor the suggestions (e.g., flight routes from {origin}, or comparing the climate/culture).
    5. HISTORY: provide 2-3 sentences of deep historical context for EVERY landmark.
    
    JSON structure:
    {{
        "name": "{destination}",
        "country": "...",
        "history": "Concise 2-sentence background of the overall city.",
        "ai_powered": true,
        "itinerary": [
            {{
                "day": 1,
                "title": "Creative Day Title",
                "events": [
                    {{
                        "time_window": "09:30 AM - 01:00 PM",
                        "activity": "Activity Name",
                        "exact_landmark": "Landmark Name",
                        "location_address": "Full Address",
                        "description": "Rich description",
                        "historical_context": "2-3 sentences.",
                        "is_must_see": true,
                        "entry_fee": "INR ...",
                        "transport_instructions": "Detailed instructions",
                        "google_maps": "URL",
                        "tip": "Insightful tip"
                    }}
                ]
            }}
        ],
        "hotels": [
            {{ "name": "...", "rating": 4.8, "price_per_night": 8000, "amenities": ["..."], "image": "" }}
        ],
        "flights": [
            {{ "airline": "...", "route": "{origin} to {destination}", "price": ..., "type": "Direct", "duration": "..." }}
        ],
        "budget_estimate": {{
            "total": ...,
            "breakdown": {{ "flight": ..., "accommodation": ..., "food": ..., "activities": ..., "transport": ... }}
        }},
        "booking_links": {{
            "hotel_booking": "https://www.booking.com",
            "flight_booking": "https://www.google.com/travel/flights",
            "uber_deep_link": "https://m.uber.com"
        }},
        "metro_system": "Local Transit Name",
        "metro_day_pass_price_inr": ...,
        "metro_unlimited_pass_price_inr": ...
    }}
    Ensure all prices are in INR. Make the advice realistic and high-end.
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        print(f"[AI] Gemini Response Received")
        text = response.text.strip()
        # Clean up possible markdown code blocks
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

        try:
            plan = json.loads(text)
        except Exception as json_err:
            print(f"[AI] JSON Parse Error: {json_err} | Raw: {text[:200]}")
            raise json_err
        
        # Deep Linking for Flights (Google Flights)
        origin_enc = urllib.parse.quote(origin)
        dest_enc = urllib.parse.quote(destination)
        plan["booking_links"]["flight_booking"] = f"https://www.google.com/travel/flights?q=Flights+from+{origin_enc}+to+{dest_enc}"
        
        # Add gallery photos
        plan["gallery"] = get_unsplash_photos(destination, count=8)
        
        # Enrich events with specific images and fix hotel images
        for day in plan.get("itinerary", []):
            for event in day.get("events", []):
                query = f"{event.get('exact_landmark', event.get('activity'))} {destination}"
                photos = get_unsplash_photos(query, count=1)
                event["image"] = photos[0]["url"] if photos else "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=800&q=80"

        # Ensure image for hotels if missing and add deep link
        for hotel in plan.get("hotels", []):
            hotel_name_enc = urllib.parse.quote(hotel.get('name', 'Hotel'))
            hotel["booking_url"] = f"https://www.google.com/search?q={hotel_name_enc}+{dest_enc}+booking"
            if not hotel.get("image"):
                hotel["image"] = "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=500&q=60"
        
        return plan
    except Exception as e:
        print(f"[AI] Gemini Error: {e}")
        fallback = get_procedural_fallback(destination, days, budget, origin)
        fallback["gallery"] = get_unsplash_photos(destination, count=8)
        return fallback

if __name__ == "__main__":
    # Quick Test
    print(json.dumps(get_trip_plan("Paris", 2, "luxury"), indent=2))

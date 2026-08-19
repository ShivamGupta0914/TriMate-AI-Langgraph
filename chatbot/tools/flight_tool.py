import airportsdata
import pycountry
import requests

from chatbot.config import (
    AVIATION_API_KEY,
    AVIATION_API_BASE_URL,
)


# ---------------------------------------------------------
# Airport data
# ---------------------------------------------------------

AIRPORTS = airportsdata.load("IATA")


# ---------------------------------------------------------
# Common country aliases
# ---------------------------------------------------------

COUNTRY_ALIASES = {
    "usa": "US",
    "u.s.a": "US",
    "u.s.": "US",
    "america": "US",
    "united states": "US",

    "uk": "GB",
    "u.k.": "GB",
    "britain": "GB",
    "england": "GB",

    "uae": "AE",
    "dubai": "AE",

    "south korea": "KR",
    "korea": "KR",

    "russia": "RU",
    "vietnam": "VN",
    "bangladesh": "BD",
    "india": "IN",
    "japan": "JP",
    "china": "CN",
    "singapore": "SG",
    "malaysia": "MY",
    "thailand": "TH",
    "indonesia": "ID",
    "nepal": "NP",
    "qatar": "QA",
    "saudi arabia": "SA",
    "turkey": "TR",
    "canada": "CA",
    "australia": "AU",
    "germany": "DE",
    "france": "FR",
    "italy": "IT",
    "spain": "ES",
}


# ---------------------------------------------------------
# Preferred airport for country-level searches
# ---------------------------------------------------------

COUNTRY_MAIN_AIRPORT = {
    "IN": "DEL",
    "BD": "DAC",
    "JP": "NRT",
    "US": "JFK",
    "GB": "LHR",
    "AE": "DXB",
    "SG": "SIN",
    "MY": "KUL",
    "TH": "BKK",
    "ID": "CGK",
    "CN": "PEK",
    "KR": "ICN",
    "NP": "KTM",
    "QA": "DOH",
    "SA": "JED",
    "TR": "IST",
    "CA": "YYZ",
    "AU": "SYD",
    "DE": "FRA",
    "FR": "CDG",
    "IT": "FCO",
    "ES": "MAD",
}


# ---------------------------------------------------------
# Preferred airport for common cities
# ---------------------------------------------------------

CITY_MAIN_AIRPORT = {
    "delhi": "DEL",
    "new delhi": "DEL",
    "mumbai": "BOM",
    "kolkata": "CCU",
    "chennai": "MAA",
    "bangalore": "BLR",
    "bengaluru": "BLR",
    "tokyo": "NRT",
    "osaka": "KIX",
    "kyoto": "KIX",
    "new york": "JFK",
    "london": "LHR",
    "dubai": "DXB",
    "singapore": "SIN",
    "kuala lumpur": "KUL",
    "bangkok": "BKK",
    "doha": "DOH",
    "istanbul": "IST",
    "toronto": "YYZ",
    "sydney": "SYD",
    "paris": "CDG",
    "rome": "FCO",
    "madrid": "MAD",
    "frankfurt": "FRA",
    "dhaka": "DAC",
}


# ---------------------------------------------------------
# Helpers
# ---------------------------------------------------------

def normalize(text: str) -> str:
    return " ".join(text.lower().strip().split())


def country_name_to_code(location: str) -> str | None:
    location = normalize(location)

    # Known aliases
    if location in COUNTRY_ALIASES:
        return COUNTRY_ALIASES[location]

    # pycountry lookup
    try:
        country = pycountry.countries.lookup(location)
        return country.alpha_2
    except LookupError:
        return None


def get_airport_for_country(country_code: str) -> str | None:
    """
    First use our preferred airport.
    Otherwise find a reasonable airport from airportsdata.
    """

    preferred = COUNTRY_MAIN_AIRPORT.get(country_code)

    if preferred and preferred in AIRPORTS:
        return preferred

    candidates = []

    for iata, airport in AIRPORTS.items():
        airport_country = str(
            airport.get("country", "")
        ).upper().strip()

        if airport_country != country_code:
            continue

        name = str(airport.get("name", "")).lower()

        score = 0

        if "international" in name:
            score += 20

        if "intl" in name:
            score += 10

        candidates.append((score, iata))

    if not candidates:
        return None

    candidates.sort(reverse=True)

    return candidates[0][1]


def resolve_location_to_iata(location: str) -> str | None:
    """
    Convert a user-provided city, country, or IATA code
    into an airport IATA code.
    """

    if not location:
        return None

    location = normalize(location)

    # Example: DEL
    if len(location) == 3 and location.upper() in AIRPORTS:
        return location.upper()

    # Example: Delhi
    city_airport = CITY_MAIN_AIRPORT.get(location)

    if city_airport:
        return city_airport

    # Example: India / Japan / Bangladesh
    country_code = country_name_to_code(location)

    if country_code:
        return get_airport_for_country(country_code)

    # Fallback: search airport database by city name
    matches = []

    for iata, airport in AIRPORTS.items():

        city = normalize(str(airport.get("city", "")))
        name = normalize(str(airport.get("name", "")))

        score = 0

        if city == location:
            score += 100

        elif location in city:
            score += 50

        if location in name:
            score += 20

        if "international" in name:
            score += 10

        if score > 0:
            matches.append((score, iata))

    if not matches:
        return None

    matches.sort(reverse=True)

    return matches[0][1]


# ---------------------------------------------------------
# Format API response
# ---------------------------------------------------------

def format_flight(flight: dict) -> str:

    airline = (
        flight.get("airline", {}).get("name")
        or "Unknown airline"
    )

    flight_number = (
        flight.get("flight", {}).get("iata")
        or "Unknown flight number"
    )

    status = flight.get("flight_status") or "Unknown"

    departure = flight.get("departure", {}) or {}
    arrival = flight.get("arrival", {}) or {}

    dep_airport = departure.get("airport") or "Unknown"
    dep_iata = departure.get("iata") or "Unknown"
    dep_terminal = departure.get("terminal") or "N/A"
    dep_gate = departure.get("gate") or "N/A"
    dep_scheduled = departure.get("scheduled") or "Unknown"
    dep_delay = departure.get("delay")

    arr_airport = arrival.get("airport") or "Unknown"
    arr_iata = arrival.get("iata") or "Unknown"
    arr_terminal = arrival.get("terminal") or "N/A"
    arr_gate = arrival.get("gate") or "N/A"
    arr_scheduled = arrival.get("scheduled") or "Unknown"
    arr_delay = arrival.get("delay")

    return f"""
Airline: {airline}
Flight: {flight_number}
Status: {status}

Departure:
- Airport: {dep_airport}
- IATA: {dep_iata}
- Terminal: {dep_terminal}
- Gate: {dep_gate}
- Scheduled: {dep_scheduled}
- Delay: {f"{dep_delay} minutes" if dep_delay is not None else "N/A"}

Arrival:
- Airport: {arr_airport}
- IATA: {arr_iata}
- Terminal: {arr_terminal}
- Gate: {arr_gate}
- Scheduled: {arr_scheduled}
- Delay: {f"{arr_delay} minutes" if arr_delay is not None else "N/A"}
""".strip()


# ---------------------------------------------------------
# Tool
# ---------------------------------------------------------

def search_flights(
    departure: str | None = None,
    arrival: str | None = None,
    limit: int = 10,
) -> str:
    """
    Search live flight information.

    Args:
        departure:
            Departure location. Can be a city, country, or
            IATA airport code.

            Examples:
            - Delhi
            - India
            - Bangladesh
            - DAC

        arrival:
            Arrival location. Can be a city, country, or
            IATA airport code.

            Examples:
            - Tokyo
            - Japan
            - NRT

        limit:
            Maximum number of flights to return.

    Examples:
        User: "Show flights from Bangladesh to Japan"
        Tool args:
        departure="Bangladesh"
        arrival="Japan"

        User: "Show flights from DEL to NRT"
        Tool args:
        departure="DEL"
        arrival="NRT"
    """
    departure = departure.split(", ")[0]
    arrival = arrival.split(", ")[0]

    if not AVIATION_API_KEY:
        return "Flight API error: AVIATION_API_KEY is missing."

    # Resolve locations deterministically.
    dep_iata = resolve_location_to_iata(departure) if departure else None
    arr_iata = resolve_location_to_iata(arrival) if arrival else None

    # Validate user/LLM-provided locations.
    if departure and not dep_iata:
        return (
            f"Could not determine an airport for departure "
            f"location: {departure}"
        )

    if arrival and not arr_iata:
        return (
            f"Could not determine an airport for arrival "
            f"location: {arrival}"
        )

    params = {
        "access_key": AVIATION_API_KEY,
        "limit": min(limit, 100),
    }

    if dep_iata:
        params["dep_iata"] = dep_iata

    if arr_iata:
        params["arr_iata"] = arr_iata

    try:
        response = requests.get(
            AVIATION_API_BASE_URL,
            params=params,
            timeout=30,
        )

        response.raise_for_status()

        data = response.json()

    except requests.exceptions.RequestException as e:
        return f"Flight API request failed: {e}"

    except ValueError:
        return "Flight API returned invalid JSON."

    if "error" in data:

        error = data["error"]

        return (
            "Flight API error:\n"
            f"Code: {error.get('code', 'Unknown')}\n"
            f"Message: {error.get('message', 'Unknown error')}"
        )

    flights = data.get("data", [])

    if not flights:

        if dep_iata and arr_iata:
            route = f"{dep_iata} → {arr_iata}"
        elif dep_iata:
            route = f"from {dep_iata}"
        elif arr_iata:
            route = f"to {arr_iata}"
        else:
            route = "globally"

        return (
            f"No live flight data found {route}.\n\n"
            "Note: AviationStack provides live/status flight "
            "data, not ticket prices."
        )

    if dep_iata and arr_iata:
        route_info = (
            f"Live flights from {dep_iata} to {arr_iata}"
        )

    elif dep_iata:
        route_info = f"Live flights from {dep_iata}"

    elif arr_iata:
        route_info = f"Live flights to {arr_iata}"

    else:
        route_info = "Global live flights"

    formatted = [
        format_flight(flight)
        for flight in flights[:limit]
    ]

    return (
        f"{route_info}\n\n"
        + "\n\n---\n\n".join(formatted)
    )
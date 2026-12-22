from __future__ import annotations

import json
import math
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class WeatherState:
    source: str
    label: str
    condition: str
    temperature_c: float
    precipitation_mm: float
    cloud_cover: float
    wind_speed_kmh: float
    wind_direction_deg: float
    humidity: float
    pressure_hpa: float
    is_day: bool
    intensity: float
    latitude: float | None = None
    longitude: float | None = None

    def to_json(self) -> dict[str, Any]:
        return asdict(self)


# Valid ranges for numeric weather values. Out-of-range values are clamped.
WEATHER_RANGES: dict[str, tuple[float, float]] = {
    "temperature_c": (-90, 60),
    "precipitation_mm": (0, 500),
    "cloud_cover": (0, 100),
    "wind_speed_kmh": (0, 400),
    "wind_direction_deg": (0, 360),
    "humidity": (0, 100),
    "pressure_hpa": (300, 1100),
    "intensity": (0, 1),
}
MAX_RESPONSE_BYTES = 1024 * 1024


def bounded(name: str, value: float) -> float:
    """Clamp a weather value to its valid range; non-finite values raise ValueError."""
    try:
        finite = math.isfinite(value)
    except (TypeError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not finite:
        raise ValueError(f"{name} must be a finite number")
    low, high = WEATHER_RANGES[name]
    return max(low, min(high, value))


def api_number(current: dict[str, Any], key: str, default: float) -> float:
    try:
        return float(current.get(key, default))
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"Weather API returned an invalid {key}") from exc


def parse_json(text: str) -> Any:
    """Parse JSON; input nested too deeply to decode raises ValueError like other bad JSON."""
    try:
        return json.loads(text)
    except RecursionError as exc:
        raise ValueError("JSON is nested too deeply") from exc


def strip_control_characters(text: str) -> str:
    return "".join(char for char in text if unicodedata.category(char) != "Cc")


def finite_number(name: str, value: Any) -> float:
    """Return value as a float; booleans, non-numbers and non-finite numbers raise ValueError."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"Weather API returned an invalid {name}")
    try:
        number = float(value)
    except OverflowError as exc:
        raise ValueError(f"Weather API returned an invalid {name}") from exc
    if not math.isfinite(number):
        raise ValueError(f"Weather API returned an invalid {name}")
    return number


WMO_CONDITIONS = {
    0: "clear",
    1: "clear",
    2: "cloud",
    3: "cloud",
    45: "fog",
    48: "fog",
    51: "rain",
    53: "rain",
    55: "rain",
    56: "rain",
    57: "rain",
    61: "rain",
    63: "rain",
    65: "rain",
    66: "rain",
    67: "rain",
    71: "snow",
    73: "snow",
    75: "snow",
    77: "snow",
    80: "rain",
    81: "rain",
    82: "rain",
    85: "snow",
    86: "snow",
    95: "storm",
    96: "storm",
    99: "storm",
}


def load_weather_json(path: Path) -> WeatherState:
    data = parse_json(path.read_text())
    if not isinstance(data, dict):
        raise ValueError("Weather JSON must be an object")
    fields = set(WeatherState.__dataclass_fields__)
    optional = {"latitude", "longitude"}
    if not (fields - optional) <= set(data) <= fields:
        unknown = sorted(set(data) - fields)
        missing = sorted(fields - optional - set(data))
        raise ValueError(f"Weather JSON fields differ from WeatherState: unknown={unknown} missing={missing}")
    for name in ("source", "label"):
        if not isinstance(data[name], str):
            raise ValueError(f"Weather JSON field {name} must be a string")
    if not isinstance(data["is_day"], bool):
        raise ValueError("Weather JSON field is_day must be a boolean")
    if not isinstance(data["condition"], str):
        raise ValueError("Weather JSON field condition must be a string")
    values: dict[str, Any] = {}
    for name in WEATHER_RANGES:
        values[name] = bounded(name, json_number(name, data[name]))
    coordinates: dict[str, float | None] = {}
    for name in ("latitude", "longitude"):
        value = data.get(name)
        if value is None:
            coordinates[name] = None
        else:
            value = json_number(name, value)
            if not math.isfinite(value):
                raise ValueError(f"Weather JSON field {name} must be finite")
            coordinates[name] = value
    return WeatherState(
        source=data["source"],
        label=strip_control_characters(data["label"]),
        condition=normalize_condition(data["condition"]),
        is_day=data["is_day"],
        **values,
        **coordinates,
    )


def json_number(name: str, value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"Weather JSON field {name} must be a number")
    try:
        return float(value)
    except OverflowError as exc:
        raise ValueError(f"Weather JSON field {name} is out of range") from exc


def manual_weather(
    condition: str,
    label: str = "manual",
    temperature_c: float = 12,
    precipitation_mm: float = 0,
    cloud_cover: float = 50,
    wind_speed_kmh: float = 8,
    wind_direction_deg: float = 270,
    humidity: float = 70,
    pressure_hpa: float = 1013,
    is_day: bool = True,
    intensity: float | None = None,
) -> WeatherState:
    condition = normalize_condition(condition)
    temperature_c = bounded("temperature_c", temperature_c)
    precipitation_mm = bounded("precipitation_mm", precipitation_mm)
    cloud_cover = bounded("cloud_cover", cloud_cover)
    wind_speed_kmh = bounded("wind_speed_kmh", wind_speed_kmh)
    wind_direction_deg = bounded("wind_direction_deg", wind_direction_deg)
    humidity = bounded("humidity", humidity)
    pressure_hpa = bounded("pressure_hpa", pressure_hpa)
    inferred = infer_intensity(condition, precipitation_mm, cloud_cover, wind_speed_kmh, humidity, temperature_c)
    return WeatherState(
        source="manual",
        label=label,
        condition=condition,
        temperature_c=temperature_c,
        precipitation_mm=precipitation_mm,
        cloud_cover=cloud_cover,
        wind_speed_kmh=wind_speed_kmh,
        wind_direction_deg=wind_direction_deg,
        humidity=humidity,
        pressure_hpa=pressure_hpa,
        is_day=is_day,
        intensity=inferred if intensity is None else bounded("intensity", intensity),
    )


def fetch_weather(place: str | None, latitude: float | None, longitude: float | None) -> WeatherState:
    if latitude is None or longitude is None:
        if not place:
            raise ValueError("Provide --place or both --lat and --lon")
        latitude, longitude, label = geocode_place(place)
    else:
        label = strip_control_characters(place or f"{latitude:.3f},{longitude:.3f}")
    if not (math.isfinite(latitude) and math.isfinite(longitude)):
        raise ValueError("Latitude and longitude must be finite")
    params = urllib.parse.urlencode(
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": ",".join(
                [
                    "temperature_2m",
                    "relative_humidity_2m",
                    "precipitation",
                    "weather_code",
                    "cloud_cover",
                    "surface_pressure",
                    "wind_speed_10m",
                    "wind_direction_10m",
                    "is_day",
                ]
            ),
            "timezone": "auto",
        }
    )
    url = f"https://api.open-meteo.com/v1/forecast?{params}"
    data = read_json_url(url)
    if not isinstance(data, dict):
        raise ValueError("Weather API response must be an object")
    current = data.get("current")
    if not isinstance(current, dict):
        raise ValueError("Weather API response is missing a current object")
    code = int(finite_number("weather_code", current.get("weather_code", 0)))
    condition = normalize_condition(WMO_CONDITIONS.get(code, "cloud"))
    temp = bounded("temperature_c", api_number(current, "temperature_2m", 12))
    precip = bounded("precipitation_mm", api_number(current, "precipitation", 0))
    cloud = bounded("cloud_cover", api_number(current, "cloud_cover", 50))
    wind = bounded("wind_speed_kmh", api_number(current, "wind_speed_10m", 0))
    humidity = bounded("humidity", api_number(current, "relative_humidity_2m", 70))
    pressure = bounded("pressure_hpa", api_number(current, "surface_pressure", 1013))
    wind_direction = bounded("wind_direction_deg", api_number(current, "wind_direction_10m", 270))
    intensity = infer_intensity(condition, precip, cloud, wind, humidity, temp)
    if temp >= 30 and condition in {"clear", "cloud"}:
        condition = "heat"
        intensity = max(intensity, clamp01((temp - 27) / 12))
    return WeatherState(
        source="open-meteo",
        label=label,
        condition=condition,
        temperature_c=temp,
        precipitation_mm=precip,
        cloud_cover=cloud,
        wind_speed_kmh=wind,
        wind_direction_deg=wind_direction,
        humidity=humidity,
        pressure_hpa=pressure,
        is_day=bool(current.get("is_day", 1)),
        intensity=intensity,
        latitude=float(latitude),
        longitude=float(longitude),
    )


def geocode_place(place: str) -> tuple[float, float, str]:
    params = urllib.parse.urlencode({"name": place, "count": 1, "language": "en", "format": "json"})
    url = f"https://geocoding-api.open-meteo.com/v1/search?{params}"
    data = read_json_url(url)
    if not isinstance(data, dict):
        raise ValueError("Geocoding API response must be an object")
    results = data.get("results")
    if results is None:
        results = []
    if not isinstance(results, list):
        raise ValueError("Geocoding API results must be a list")
    if not results:
        raise ValueError(f"Could not geocode place: {place}")
    hit = results[0]
    if not isinstance(hit, dict):
        raise ValueError("Geocoding API result must be an object")
    parts = [hit.get("name"), hit.get("admin1"), hit.get("country")]
    label = strip_control_characters(", ".join(str(part) for part in parts if part))
    return finite_number("latitude", hit.get("latitude")), finite_number("longitude", hit.get("longitude")), label


class RefuseRedirects(urllib.request.HTTPRedirectHandler):
    """The two API addresses answer directly, so a redirect is reported as an HTTP error."""

    def http_error_302(self, req, fp, code, msg, headers):
        return None

    http_error_301 = http_error_303 = http_error_307 = http_error_308 = http_error_302


def open_url(request: urllib.request.Request, timeout: float):
    try:
        return urllib.request.build_opener(RefuseRedirects).open(request, timeout=timeout)
    except urllib.error.HTTPError as exc:
        exc.close()
        raise


def read_json_url(url: str) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"User-Agent": "codex-pet-weather/0.1"})
    with open_url(request, timeout=20) as response:
        body = response.read(MAX_RESPONSE_BYTES + 1)
    if len(body) > MAX_RESPONSE_BYTES:
        raise ValueError(f"Response is larger than {MAX_RESPONSE_BYTES} bytes")
    return parse_json(body.decode("utf-8"))


def normalize_condition(condition: str) -> str:
    key = condition.strip().lower().replace("_", "-")
    aliases = {
        "sun": "clear",
        "sunny": "clear",
        "cloudy": "cloud",
        "overcast": "cloud",
        "mist": "fog",
        "drizzle": "rain",
        "thunderstorm": "storm",
        "hot": "heat",
        "windy": "wind",
    }
    key = aliases.get(key, key)
    if key not in {"clear", "cloud", "rain", "fog", "snow", "storm", "heat", "wind"}:
        raise ValueError(f"Unsupported weather condition: {condition}")
    return key


def infer_intensity(
    condition: str,
    precipitation_mm: float,
    cloud_cover: float,
    wind_speed_kmh: float,
    humidity: float,
    temperature_c: float,
) -> float:
    if condition == "clear":
        return clamp01((100 - cloud_cover) / 100)
    if condition == "cloud":
        return clamp01(cloud_cover / 100)
    if condition == "rain":
        return clamp01(precipitation_mm / 4 + wind_speed_kmh / 80)
    if condition == "fog":
        return clamp01(humidity / 100 * 0.7 + cloud_cover / 300)
    if condition == "snow":
        return clamp01(precipitation_mm / 3 + (0 - temperature_c) / 20)
    if condition == "storm":
        return clamp01(0.55 + precipitation_mm / 8 + wind_speed_kmh / 100)
    if condition == "heat":
        return clamp01((temperature_c - 26) / 14 + (100 - cloud_cover) / 300)
    if condition == "wind":
        return clamp01(wind_speed_kmh / 65)
    return 0.5


def clamp01(value: float) -> float:
    if not math.isfinite(value):
        return 0.0
    return max(0.0, min(1.0, value))

import math
import statistics

STEP_DEG = 0.00025  # ~25 метров в широте

def fetch_vacancies(q: str | None, area: int = 1) -> list[dict]:
    """Единственное место, откуда приходят данные.
    Сейчас — заглушка. Сюда же встанет вызов api.hh.ru."""

    # --- ЗАГЛУШКА ---
    return [
        {"title": "Python-разработчик", "salary": "250 000 – 350 000 руб.",
         "employer": "Яндекс", "url": "#", "city": "Москва",
         "lat": 55.753630, "lng": 37.620070},
        {"title": "Backend-разработчик", "salary": "200 000 руб.",
         "employer": "Ozon", "url": "#", "city": "Москва",
         "lat": 55.738000, "lng": 37.515000},
        {"title": "Data Engineer", "salary": None,
         "employer": "Сбер", "url": "#", "city": "Москва",
         "lat": 55.796000, "lng": 37.705000},
        {"title": "Backend-разработчик", "salary": None,
         "employer": "Ozon", "url": "#", "city": "Москва",
         "lat": 55.738000, "lng": 37.515000},  # дубль координат — для проверки спирали
    ]

    # --- сюда встанет реальный запрос к HH ---
    # import httpx
    # r = httpx.get("https://api.hh.ru/vacancies",
    #               params={"text": q, "area": area, "per_page": 50})
    # ...


def spread_duplicates(data: list[dict]) -> None:
    """Точки с одинаковыми координатами раскладывает по спирали."""
    seen = {}
    for p in data:
        if p["lat"] is None:
            continue
        key = (round(p["lat"], 6), round(p["lng"], 6))
        n = seen.get(key, 0)
        seen[key] = n + 1
        if n == 0:
            continue
        ring = (n + 9) // 10
        angle = (n % 10) * math.radians(36)
        r = STEP_DEG * ring
        dx = r * math.cos(angle) / max(math.cos(math.radians(p["lat"])), 0.01)
        p["lat"] = round(p["lat"] + r, 6)
        p["lng"] = round(p["lng"] + dx, 6)


def map_points(q: str | None = None, area: int = 1) -> dict:
    data = fetch_vacancies(q, area)

    for p in data:
        has = p.get("lat") is not None and p.get("lng") is not None
        p["approx"] = not has
        p["lat"] = round(p["lat"], 6) if has else None
        p["lng"] = round(p["lng"], 6) if has else None

    spread_duplicates(data)

    exact = [p for p in data if not p["approx"]]
    if exact:
        center = [statistics.median(p["lng"] for p in exact),
                  statistics.median(p["lat"] for p in exact)]
    else:
        center = [37.620070, 55.753630]

    return {"points": data, "center": center}

import os
import requests
from fastapi import HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse

TRUDVSEM_URL = "https://opendata.trudvsem.ru/api/v1/vacancies"
SJ_URL = "https://api.superjob.ru/2.0/vacancies/"

CITY_COORDS = {
    "Москва": (55.7536, 37.6207), "Санкт-Петербург": (59.9386, 30.3141),
    "Новосибирск": (55.0084, 82.9357), "Екатеринбург": (56.8389, 60.6057),
    "Казань": (55.7963, 49.1088), "Нижний Новгород": (56.3269, 44.0059),
    "Краснодар": (45.0355, 38.9753), "Самара": (53.1959, 50.1002),
}


def _fmt_salary(frm, to):
    if frm and to:
        return f"{frm:,} — {to:,} руб.".replace(",", " ")
    if frm:
        return f"от {frm:,} руб.".replace(",", " ")
    if to:
        return f"до {to:,} руб.".replace(",", " ")
    return None


def _geo(city):
    if not city:
        return None, None, True
    clean = city.split(",")[0].strip().lower()
    for name, coords in CITY_COORDS.items():
        if name.lower() == clean:
            return coords[0], coords[1], False
    return None, None, True


def _from_trudvsem(q, city, s_from, limit):
    params = {"text": q, "limit": limit, "offset": 0}
    r = requests.get(TRUDVSEM_URL, params=params, timeout=60)
    r.raise_for_status()
    out = []
    for wrap in r.json().get("results", {}).get("vacancies", []):
        v = wrap.get("vacancy", {})
        name = v.get("job-name") or v.get("vacancy_name") or ""
        region = ((v.get("region") or {}).get("name") or
                  (v.get("address") or {}).get("location") or "")
        city_name = region.split(",")[0].strip()
        if city and city_name.lower() != city.lower():
            continue
        s_min, s_max = v.get("salary_min"), v.get("salary_max")
        if s_from and (s_min or 0) < s_from:
            continue
        lat, lng, approx = _geo(city_name)
        out.append({
            "source": "trudvsem",
            "url": v.get("vac_url") or "",
            "title": name,
            "salary": _fmt_salary(s_min, s_max),
            "employer": (v.get("company") or {}).get("name", ""),
            "city": city_name or None,
            "lat": lat,
            "lng": lng,
            "approx": approx,
        })
    return out


def _from_superjob(q, city, s_from, s_to, limit):
    key = os.environ.get("SUPERJOB_KEY")
    if not key:
        return []
    params = {"keyword": q, "count": limit, "page": 0}
    if city:
        params["town"] = city
    if s_from:
        params["payment_from"] = s_from
    if s_to:
        params["payment_to"] = s_to
    r = requests.get(SJ_URL, params=params,
                     headers={"X-Api-App-Id": key}, timeout=30)
    r.raise_for_status()
    out = []
    for o in r.json().get("objects", []):
        city_name = (o.get("town") or {}).get("name")
        lat, lng, approx = _geo(city_name or "")
        out.append({
            "source": "superjob",
            "url": o.get("link") or "",
            "title": o.get("profession") or "",
            "salary": _fmt_salary(o.get("payment_from"), o.get("payment_to")),
            "employer": o.get("firm_name") or "",
            "city": city_name,
            "lat": lat,
            "lng": lng,
            "approx": approx,
        })
    return out


def search_vacancies(q, city, s_from, s_to, limit):
    errors, items = {}, []
    try:
        items += _from_trudvsem(q, city, s_from, limit)
    except Exception as e:
        errors["trudvsem"] = str(e)[:200]
    try:
        items += _from_superjob(q, city, s_from, s_to, limit)
    except Exception as e:
        errors["superjob"] = str(e)[:200]

    seen, unique = set(), []
    for it in items:
        key = it["url"] or f"{it['title']}|{it['employer']}"
        if key not in seen:
            seen.add(key)
            unique.append(it)
    return {"count": len(unique), "items": unique, "errors": errors}


def search_page(request: Request):
    if not request.cookies.get("access_token"):
        return RedirectResponse("/", status_code=302)
    return FileResponse("static/search.html")


def api_search(q: str = "", city: str = "", salary_from: int = None,
               salary_to: int = None, limit: int = 30):
    if not q.strip():
        raise HTTPException(status_code=422, detail="Пустой поисковый запрос")
    return search_vacancies(q.strip(), city, salary_from, salary_to, min(limit, 100))

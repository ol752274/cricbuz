"""
cricket_api/player_data.py

Handles:
  1. Name → Player ID mapping (hardcoded dict for MVP)
  2. Fetching player data from ESPN StatsGuru and core APIs
  3. Extracting and structuring batting stats
"""

import requests
from bs4 import BeautifulSoup

# ---------------------------------------------------------------------------
# Name → ESPN Cricinfo Player ID mapping
# Add more players here as needed.
# Player IDs can be found in the URL of a player's ESPN Cricinfo profile page.
# e.g. https://www.espncricinfo.com/cricketers/virat-kohli-253802  →  253802
# ---------------------------------------------------------------------------
PLAYER_ID_MAP = {
    "virat kohli":        "253802",
    "ms dhoni":           "28081",
    "rohit sharma":       "34102",
    "sachin tendulkar":   "35320",
    "ab de villiers":     "44828",
    "kane williamson":    "277906",
    "steve smith":        "267192",
    "joe root":           "303669",
    "ben stokes":         "311158",
    "jasprit bumrah":     "625371",
    "pat cummins":        "319546",
    "babar azam":         "348144",
    "shakib al hasan":    "56143",
    "david warner":       "219889",
    "shikhar dhawan":     "434690",
    "hardik pandya":      "625383",
    "kl rahul":           "422108",
    "rishabh pant":       "835231",
    "suresh raina":       "84133",
    "yuvraj singh":       "44828",
    "harbhajan singh":    "9988",
    "ajinkya rahane":     "277916",
    "ravindra jadeja":    "234675",
    "ravichandran ashwin":"26421",
}


def resolve_player_id(name: str) -> str | None:
    """
    Returns the ESPN Cricinfo player ID for a given name (case-insensitive).
    Returns None if not found.
    """
    return PLAYER_ID_MAP.get(name.strip().lower())


# ---------------------------------------------------------------------------
# Stat extraction helpers
# ---------------------------------------------------------------------------

def _safe(value, default="N/A"):
    """Return value if truthy and not '-', else default."""
    if value is None or str(value).strip() in ("", "-", "None"):
        return default
    return value


def _parse_batting_score(score: str):
    """Return (runs, not_out) for a batting score string."""
    if not score:
        return None

    cleaned = str(score).strip()
    lower = cleaned.lower()
    if lower in ("tdnb", "dnb", "absent", "sub", "abs"):
        return None

    not_out = cleaned.endswith("*")
    trimmed = cleaned.rstrip("*")
    if trimmed in ("", "-"):
        return None

    try:
        runs = int(trimmed)
    except ValueError:
        return None

    return runs, not_out


def _format_decimal(value: float) -> str:
    formatted = f"{value:.2f}".rstrip("0").rstrip(".")
    return formatted if formatted != "" else "0"


def _fetch_player_country(player_json: dict) -> str:
    team_ref = player_json.get("team", {}).get("$ref")
    if team_ref:
        try:
            response = requests.get(team_ref, timeout=20)
            if response.status_code == 200:
                team_data = response.json()
                return team_data.get("name") or team_data.get("displayName") or team_data.get("countryCode") or "Unknown"
        except Exception:
            pass

    flag = player_json.get("flag", {})
    return flag.get("alt", "Unknown")


def _fetch_player_metadata(player_id: str) -> dict:
    athlete_url = f"http://core.espnuk.org/v2/sports/cricket/athletes/{player_id}"
    response = requests.get(athlete_url, timeout=20)
    if response.status_code == 404:
        raise RuntimeError(f"Player ID {player_id} not found.")
    response.raise_for_status()
    athlete = response.json()

    batting_style = next(
        (x.get("description") for x in athlete.get("style", []) if x.get("type") == "batting"),
        "Unknown",
    )
    bowling_style = next(
        (x.get("description") for x in athlete.get("style", []) if x.get("type") == "bowling"),
        "Unknown",
    )

    return {
        "name":          athlete.get("fullName") or athlete.get("name") or "Unknown",
        "country":       _fetch_player_country(athlete),
        "batting_style": batting_style,
        "bowling_style": bowling_style,
    }


def _aggregate_batting_stats(player_id: str, match_class: int) -> dict:
    url = (
        f"https://stats.espncricinfo.com/ci/engine/player/{player_id}.html?"
        f"class={match_class};template=results;type=batting;view=match"
    )
    response = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
    if response.status_code != 200:
        raise RuntimeError(
            f"Failed to fetch stats page for player {player_id}, class {match_class}: HTTP {response.status_code}"
        )

    soup = BeautifulSoup(response.text, "html.parser")
    tables = soup.find_all("table")
    if len(tables) < 4:
        raise RuntimeError("Could not parse batting records from ESPN StatsGuru.")

    innings = 0
    outs = 0
    total_runs = 0
    total_balls = 0
    hundreds = 0
    fifties = 0
    high_score = None
    high_score_text = "N/A"
    match_ids = set()

    for tr in tables[3].find_all("tr")[1:]:
        cells = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
        if len(cells) < 11:
            continue

        parsed = _parse_batting_score(cells[0])
        if parsed is None:
            continue

        runs, not_out = parsed
        innings += 1
        if not not_out:
            outs += 1

        if cells[2].isdigit():
            total_balls += int(cells[2])

        total_runs += runs
        if runs >= 100:
            hundreds += 1
        elif runs >= 50:
            fifties += 1

        if high_score is None or runs > high_score or (
            runs == high_score and not_out and not high_score_text.endswith("*")
        ):
            high_score = runs
            high_score_text = f"{runs}{'*' if not_out else ''}"

        match_ids.add(cells[-1])

    average = "N/A"
    if outs > 0:
        average = _format_decimal(total_runs / outs)

    strike_rate = "N/A"
    if total_balls > 0:
        strike_rate = _format_decimal(total_runs / total_balls * 100)

    return {
        "matches":      _safe(str(len(match_ids))),
        "innings":      _safe(str(innings)),
        "runs":         _safe(str(total_runs)),
        "average":      _safe(average),
        "strike_rate":  _safe(strike_rate),
        "hundreds":     _safe(str(hundreds)),
        "fifties":      _safe(str(fifties)),
        "high_score":   _safe(high_score_text),
    }


def get_player_stats(player_id: str) -> dict:
    """
    Fetch and return structured player stats for the requested player.

    Returns a dict with keys: id, name, country, batting_style,
    bowling_style, odi, t20, test.
    """
    try:
        metadata = _fetch_player_metadata(player_id)
        return {
            "id":             player_id,
            "name":           _safe(metadata.get("name"), "Unknown"),
            "country":        _safe(metadata.get("country"), "Unknown"),
            "batting_style":  _safe(metadata.get("batting_style"), "Unknown"),
            "bowling_style":  _safe(metadata.get("bowling_style"), "Unknown"),
            "odi":            _aggregate_batting_stats(player_id, 2),
            "t20":            _aggregate_batting_stats(player_id, 3),
            "test":           _aggregate_batting_stats(player_id, 1),
        }
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to fetch player data: {exc}")
    except Exception as exc:
        raise RuntimeError(f"Failed to fetch player data: {exc}")

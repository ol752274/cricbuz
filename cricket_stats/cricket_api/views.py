"""
cricket_api/views.py

GET /api/player/?name=<player_name>

Returns structured batting stats for the requested player.
"""

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .player_data import resolve_player_id, get_player_stats, PLAYER_ID_MAP


@api_view(["GET"])
def player_stats(request):
    """
    Query param:  ?name=<player_name>   (case-insensitive)

    Success 200:
    {
        "id": "253802",
        "name": "Virat Kohli",
        "country": "India",
        "batting_style": "Right-hand bat",
        "bowling_style": "Right-arm medium",
        "odi":  { "matches": ..., "runs": ..., "average": ..., ... },
        "t20":  { ... },
        "test": { ... }
    }

    Error 400 / 404 / 502 with { "error": "<message>" }
    """
    name = request.query_params.get("name", "").strip()

    if not name:
        return Response(
            {"error": "Missing 'name' query parameter. "
                      "Example: /api/player/?name=Virat Kohli"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    player_id = resolve_player_id(name)

    if not player_id:
        # Build a friendly list of available players for the error message
        available = sorted(PLAYER_ID_MAP.keys())
        return Response(
            {
                "error": f"Player '{name}' not found in the database.",
                "available_players": [p.title() for p in available],
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    try:
        data = get_player_stats(player_id)
    except RuntimeError as exc:
        return Response(
            {"error": str(exc)},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    except Exception as exc:
        return Response(
            {"error": f"Unexpected error: {exc}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return Response(data, status=status.HTTP_200_OK)


@api_view(["GET"])
def player_list(request):
    """
    GET /api/players/
    Returns the list of all players available in the mapping.
    """
    players = [
        {"name": name.title(), "id": pid}
        for name, pid in sorted(PLAYER_ID_MAP.items())
    ]
    return Response({"players": players})

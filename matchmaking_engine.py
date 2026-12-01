from dataclasses import dataclass
from typing import Any


@dataclass
class Player:
    player_id: str
    mmr: int
    ping_ms: int
    region: str = "EU"


def create_balanced_match(
    queue: list[Player],
    team_size: int = 2,
    max_ping_ms: int = 120,
    max_mmr_diff: int = 150,
) -> dict[str, Any]:
    """
    Формирует сбалансированный матч из очереди игроков:
    - отсеивает игроков с высоким пингом;
    - удаляет дубликаты по player_id;
    - делит отсортированных по MMR игроков змейкой (1-4 vs 2-3) для баланса;
    - проверяет допустимую разницу среднего рейтинга между командами.
    """
    if team_size < 1:
        raise ValueError("Размер команды должен быть не меньше 1")

    seen_ids: set[str] = set()
    eligible_players: list[Player] = []

    for player in queue:
        if player.ping_ms <= max_ping_ms and player.player_id not in seen_ids:
            seen_ids.add(player.player_id)
            eligible_players.append(player)

    required_players = team_size * 2
    if len(eligible_players) < required_players:
        raise ValueError(
            f"Недостаточно подходящих игроков: нужно {required_players}, доступно {len(eligible_players)}"
        )

    # Берем лучших по рейтингу из доступных и распределяем змейкой для честного баланса
    selected = sorted(eligible_players, key=lambda p: p.mmr, reverse=True)[:required_players]
    team_alpha: list[Player] = []
    team_beta: list[Player] = []

    for idx, player in enumerate(selected):
        if idx % 4 in (0, 3):
            team_alpha.append(player)
        else:
            team_beta.append(player)

    avg_alpha = sum(p.mmr for p in team_alpha) / team_size
    avg_beta = sum(p.mmr for p in team_beta) / team_size
    mmr_diff = abs(avg_alpha - avg_beta)

    if mmr_diff > max_mmr_diff:
        raise ValueError(
            f"Дисбаланс команд: разница среднего MMR ({mmr_diff:.1f}) превышает лимит {max_mmr_diff}"
        )

    return {
        "team_alpha": team_alpha,
        "team_beta": team_beta,
        "avg_mmr_alpha": round(avg_alpha, 1),
        "avg_mmr_beta": round(avg_beta, 1),
        "mmr_diff": round(mmr_diff, 1),
    }


def analyze_game_logs(log_lines: list[str]) -> dict[str, Any]:
    """
    Парсит игровые логи, классифицирует критические сбои (CRASH, DESYNC, TIMEOUT)
    и формирует структурированную сводку для QA-аналитики и передачи в LLM.
    """
    summary = {
        "total_lines": len(log_lines),
        "crashes": [],
        "desyncs": [],
        "timeouts": [],
        "has_critical_issues": False,
    }

    for line in log_lines:
        clean_line = line.strip()
        if not clean_line:
            continue

        upper_line = clean_line.upper()
        if "CRASH" in upper_line or "FATAL" in upper_line:
            summary["crashes"].append(clean_line)
        elif "DESYNC" in upper_line:
            summary["desyncs"].append(clean_line)
        elif "TIMEOUT" in upper_line:
            summary["timeouts"].append(clean_line)

    summary["has_critical_issues"] = bool(
        summary["crashes"] or summary["desyncs"] or summary["timeouts"]
    )
    return summary

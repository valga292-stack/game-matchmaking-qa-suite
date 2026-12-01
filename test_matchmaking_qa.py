import pytest
from matchmaking_engine import Player, analyze_game_logs, create_balanced_match


@pytest.fixture
def sample_queue() -> list[Player]:
    return [
        Player(player_id="p1", mmr=1500, ping_ms=35),
        Player(player_id="p2", mmr=1480, ping_ms=42),
        Player(player_id="p3", mmr=1420, ping_ms=50),
        Player(player_id="p4", mmr=1400, ping_ms=28),
        Player(player_id="p5_lag", mmr=1600, ping_ms=250),  # Высокий пинг -> должен отсеяться
        Player(player_id="p1", mmr=1500, ping_ms=35),      # Дубликат -> должен отсеяться
    ]


def test_create_balanced_match_success(sample_queue):
    match = create_balanced_match(sample_queue, team_size=2, max_ping_ms=120, max_mmr_diff=100)

    assert len(match["team_alpha"]) == 2
    assert len(match["team_beta"]) == 2

    all_ids = [p.player_id for p in match["team_alpha"] + match["team_beta"]]
    assert "p5_lag" not in all_ids
    assert len(set(all_ids)) == 4
    assert match["mmr_diff"] <= 100


def test_create_balanced_match_insufficient_players():
    short_queue = [
        Player(player_id="p1", mmr=1200, ping_ms=30),
        Player(player_id="p2", mmr=1210, ping_ms=30),
    ]
    with pytest.raises(ValueError, match="Недостаточно подходящих игроков"):
        create_balanced_match(short_queue, team_size=2)


def test_create_balanced_match_imbalance_error():
    unbalanced_queue = [
        Player(player_id="pro1", mmr=4500, ping_ms=20),
        Player(player_id="new1", mmr=1000, ping_ms=25),
        Player(player_id="new2", mmr=950, ping_ms=30),
        Player(player_id="new3", mmr=900, ping_ms=35),
    ]
    with pytest.raises(ValueError, match="Дисбаланс команд"):
        create_balanced_match(unbalanced_queue, team_size=2, max_mmr_diff=100)


@pytest.mark.parametrize("invalid_size", [0, -1])
def test_create_balanced_match_invalid_team_size(sample_queue, invalid_size):
    with pytest.raises(ValueError, match="Размер команды"):
        create_balanced_match(sample_queue, team_size=invalid_size)


def test_analyze_game_logs_detects_critical_issues():
    raw_logs = [
        "[INFO] Match #401 started on EU-West",
        "[WARN] Packet loss 2% for player p3",
        "[ERROR] Client CRASH in combat_engine.cpp:412",
        "[ERROR] State DESYNC detected at tick 1840",
        "[ERROR] Gateway TIMEOUT waiting for inventory service",
    ]
    report = analyze_game_logs(raw_logs)

    assert report["total_lines"] == 5
    assert report["has_critical_issues"] is True
    assert len(report["crashes"]) == 1
    assert len(report["desyncs"]) == 1
    assert len(report["timeouts"]) == 1


def test_analyze_game_logs_clean_session():
    clean_logs = [
        "[INFO] Match #402 initialized",
        "[INFO] Players connected: 4/4",
        "[INFO] Match finished cleanly. Winner: Alpha",
    ]
    report = analyze_game_logs(clean_logs)

    assert report["has_critical_issues"] is False
    assert report["crashes"] == []
    assert report["desyncs"] == []
    assert report["timeouts"] == []

# Game Matchmaking & Log Anomaly QA Suite

![Game Matchmaking & Log QA Tests](https://github.com)

Automated QA framework written in Python and Pytest for testing multiplayer RTS matchmaking logic and parsing game server logs for critical anomalies (CRASH, DESYNC, TIMEOUT).

## Key Features & Test Coverage
- **Matchmaking Balance Engine (matchmaking_engine.py):**
  - Filters out high-latency players (ping_ms > threshold) and duplicate session IDs.
  - Snake-draft team balancing (1-4 vs 2-3 by MMR) with strict maximum rating difference validation.
  - Boundary and negative testing (team_size <= 0, insufficient queue size, severe MMR imbalance).
- **Game Log Analyzer (analyze_game_logs):**
  - Parses raw server/client log streams to detect and classify critical defects (CRASH, FATAL, DESYNC, TIMEOUT).
  - Generates structured JSON-ready summaries suitable for automated alerting and LLM-assisted triage.
- **CI/CD Pipeline (.github/workflows/run-tests.yml):**
  - Automatically executes the test suite on every push via GitHub Actions and publishes a self-contained HTML test report artifact.

## Project Structure
game-matchmaking-qa-suite/
├── .github/workflows/
│   └── run-tests.yml         # GitHub Actions CI/CD workflow
├── matchmaking_engine.py     # Matchmaking balancing & log anomaly parser
├── test_matchmaking_qa.py    # Parametrized Pytest test suite
├── requirements.txt          # Project dependencies
└── README.md                 # Documentation
## Quick Start
python -m pip install -r requirements.txt
python -m pytest -v

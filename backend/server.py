"""Entry point for the circuit-oracle demo server.

Must do eventlet.monkey_patch() BEFORE anything imports torch / requests / ssl
/ threading — otherwise Anthropic's HTTPX-based SDK won't yield cooperatively
during the multi-minute oracle run and WebSocket pings starve. Everything
else (Flask app, route handlers, oracle bridge) lives in
`circuit_oracle.server`; this file just bootstraps and delegates.

Run it with the circuit-oracle-dev uv env:

    cd circuit-oracle-hallucination/circuit-oracle-dev
    uv sync --extra server
    uv run python ../../backend/server.py

Or with pip:

    cd backend
    python -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    python server.py
"""

import eventlet  # noqa: E402 — must be first
eventlet.monkey_patch()  # noqa: E402 — must precede *all* other imports

from circuit_oracle.server import main  # noqa: E402

if __name__ == "__main__":
    main()

"""HTTP handlers for platform administration: settings, audit, logs, jobs, health, integrations, API clients, onboarding.

Each module is a thin adapter mounted from `maps/endpoint.json`: it reads the
request, calls the matching `src.services.platform` package, and shapes the answer.
Permission guards sit on the handlers; queries and rules live in the services.
"""

"""HTTP handlers for time and decisions: approvals, time tracking, SLA policies and intake forms.

Each module is a thin adapter mounted from `maps/endpoint.json`: it reads the
request, calls the matching `src.services.decisions` package, and shapes the answer.
Permission guards sit on the handlers; queries and rules live in the services.
"""

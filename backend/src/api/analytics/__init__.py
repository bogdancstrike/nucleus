"""HTTP handlers for analytics: aggregation, reports, dashboards, insights and metric watches.

Each module is a thin adapter mounted from `maps/endpoint.json`: it reads the
request, calls the matching `src.services.analytics` package, and shapes the answer.
Permission guards sit on the handlers; queries and rules live in the services.
"""

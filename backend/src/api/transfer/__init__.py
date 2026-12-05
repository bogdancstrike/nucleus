"""HTTP handlers for getting records in and out: exports and imports.

Each module is a thin adapter mounted from `maps/endpoint.json`: it reads the
request, calls the matching `src.services.transfer` package, and shapes the answer.
Permission guards sit on the handlers; queries and rules live in the services.
"""

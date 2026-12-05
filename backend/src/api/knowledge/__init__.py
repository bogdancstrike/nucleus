"""HTTP handlers for files and document knowledge (Q&A over collections).

Each module is a thin adapter mounted from `maps/endpoint.json`: it reads the
request, calls the matching `src.services.knowledge` package, and shapes the answer.
Permission guards sit on the handlers; queries and rules live in the services.
"""

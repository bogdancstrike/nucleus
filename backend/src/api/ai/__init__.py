"""HTTP handlers for aI features: usage guard, natural-language filters, the assistant and page help.

Each module is a thin adapter mounted from `maps/endpoint.json`: it reads the
request, calls the matching `src.services.ai` package, and shapes the answer.
Permission guards sit on the handlers; queries and rules live in the services.
"""

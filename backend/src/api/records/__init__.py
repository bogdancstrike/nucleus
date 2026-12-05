"""HTTP handlers for records: reading, writing and versioning them, and what is built on them (search, tags, relationships, the explorer).

Each module is a thin adapter mounted from `maps/endpoint.json`: it reads the
request, calls the matching `src.services.records` package, and shapes the answer.
Permission guards sit on the handlers; queries and rules live in the services.
"""

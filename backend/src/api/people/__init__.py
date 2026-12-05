"""HTTP handlers for people and access: users, groups, organizations, roles, profiles and the reader's own account.

Each module is a thin adapter mounted from `maps/endpoint.json`: it reads the
request, calls the matching `src.services.people` package, and shapes the answer.
Permission guards sit on the handlers; queries and rules live in the services.
"""

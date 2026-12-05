"""HTTP handlers for collaboration: chat, comments, the wiki, mail, notifications and live delivery.

Each module is a thin adapter mounted from `maps/endpoint.json`: it reads the
request, calls the matching `src.services.collaboration` package, and shapes the answer.
Permission guards sit on the handlers; queries and rules live in the services.
"""

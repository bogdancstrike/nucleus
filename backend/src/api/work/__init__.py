"""HTTP handlers for work planning: boards, tasks, sprints, the timeline and the calendar.

Each module is a thin adapter mounted from `maps/endpoint.json`: it reads the
request, calls the matching `src.services.work` package, and shapes the answer.
Permission guards sit on the handlers; queries and rules live in the services.
"""

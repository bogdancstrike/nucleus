"""Seeding kanban boards: boards, their lanes, and a full epic → story → task hierarchy."""

from __future__ import annotations

from src.seed import catalog
from src.seed.personal.card_placement import CardPlacer
from src.seed.personal.saved_searches import _audience
from src.seed.world import World


def _kanban(world: World) -> None:
    """Boards with a real hierarchy on them (§18).

    Three properties this builds deliberately, because each is a thing the
    board cannot demonstrate without it.

    **Every lane holds cards, and one lane is over its limit.** A board where
    the columns are empty demonstrates columns; the point of a WIP limit is the
    moment it is exceeded, and a seed where it never is has shipped an
    untested warning.

    **The hierarchy is complete**: epics hold stories, stories hold tasks and
    bugs, and the references are the board's own key. A story with no parent
    epic is the state the *service* refuses, so the seed must not create it.

    **The lane a card is in agrees with its timestamps.** A card in "Done"
    has a `completed_at`; one in the backlog has no `started_at`. The board
    computes nothing from those, but every report does — and a dataset where
    they disagree is a dataset that makes the reports look broken.
    """
    from src.models.work.kanban import Board, BoardLane

    rng = world.rng.derive("kanban")
    audience = _audience(world)
    if not audience:
        return

    for index in range(world.scale.kanban_boards):
        name, key, epics = catalog.KANBAN_BOARDS[index % len(catalog.KANBAN_BOARDS)]
        if index >= len(catalog.KANBAN_BOARDS):
            name, key = f"{name} ({index // len(catalog.KANBAN_BOARDS) + 1})", f"{key}{index}"

        # Owned by a persona in turn, so every one of them has a board to
        # open — §67 cannot be demonstrated by a dataset where the boards
        # belong to strangers.
        owner = list(world.personas.values())[index % len(world.personas)] if world.personas else rng.pick(audience)
        board = Board(
            id=rng.uuid(),
            key=key,
            name=name,
            description=rng.maybe(
                "Reviewed on Tuesdays. Anything in review for more than two "
                "days is discussed rather than left.",
                0.6,
            ),
            owner_id=owner.id,
            organization_id=owner.organization_id,
            scope=rng.weighted((("PRIVATE", 0.3), ("SHARED", 0.3), ("PUBLIC", 0.4))),
            is_archived=False,
            created_at=rng.ago(days_min=30, days_max=300),
        )
        world.kanban_boards.append(board)

        lanes = []
        for position, (lane_name, is_done) in enumerate(
            (("Backlog", False), ("Selected", False), ("In progress", False),
             ("In review", False), ("Done", True))
        ):
            lanes.append(
                BoardLane(
                    id=rng.uuid(),
                    board_id=board.id,
                    name=lane_name,
                    position=position,
                    # A limit on the two lanes where one means something. "In
                    # progress" gets a tight one on purpose: the board has to
                    # be able to show a lane over its limit.
                    wip_limit=3 if lane_name == "In progress" else (6 if lane_name == "In review" else None),
                    is_done=is_done,
                    created_at=board.created_at,
                )
            )
        world.kanban_lanes.extend(lanes)

        members = world.users_by_org.get(board.organization_id, []) or audience
        _place = CardPlacer(world, rng, board, owner, members, lanes).place

        # Epics live in the backlog: they are the plan, not the work.
        for epic_title, stories in epics:
            epic = _place("EPIC", epic_title, None, lanes[0])
            for story_title in stories:
                # Stories spread across the lanes, weighted towards the left —
                # a board where everything is done is a board nobody is using.
                lane = rng.weighted(
                    tuple(zip(lanes, (0.32, 0.18, 0.2, 0.12, 0.18), strict=True))
                )
                story = _place("STORY", story_title, epic, lane)
                for kind, piece in rng.sample(
                    catalog.KANBAN_PIECES, rng.integer(1, 3)
                ):
                    _place(kind, piece, story, rng.weighted(
                        tuple(zip(lanes, (0.35, 0.15, 0.2, 0.1, 0.2), strict=True))
                    ))

        # Every lane holds something, and one is over its limit. A board whose
        # columns are empty demonstrates columns; the point of a WIP limit is
        # the moment it is exceeded, and a seed where it never is has shipped
        # an untested warning.
        for lane in lanes:
            held = [card for card in world.kanban_cards
                    if card.board_id == board.id and card.lane_id == lane.id]
            wanted = (lane.wip_limit + 1) if lane.name == "In progress" else 1
            stories = [card for card in world.kanban_cards
                       if card.board_id == board.id and card.kind == "STORY"]
            while len(held) < wanted and stories:
                kind, piece = rng.pick(catalog.KANBAN_PIECES)
                held.append(_place(kind, piece, rng.pick(stories), lane))

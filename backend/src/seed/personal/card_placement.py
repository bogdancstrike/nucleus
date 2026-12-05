"""Placing cards on a seeded kanban board: references, positions and lane-consistent timestamps."""

from __future__ import annotations

from datetime import timedelta

from src.seed import catalog
from src.seed.support import reference
from src.seed.world import World


class CardPlacer:
    """Places cards on one board, numbering them and keeping each lane's positions.

    The lane a card lands in decides its timestamps: a card in "Done" has a
    `completed_at`, one in the backlog has no `started_at`. The random draws
    happen in a fixed order, so the seed stays deterministic.
    """

    def __init__(self, world: World, rng, board, owner, members, lanes) -> None:
        self.world, self.rng, self.board, self.owner, self.members = world, rng, board, owner, members
        self.counter = 0
        self.positions: dict = {lane.id: 0 for lane in lanes}

    def place(self, kind: str, title: str, parent, lane):
        from src.models.work.kanban import BoardCard

        world, rng, board, owner, members = self.world, self.rng, self.board, self.owner, self.members
        positions = self.positions
        self.counter += 1
        counter = self.counter
        created = rng.between(board.created_at, world.anchor)
        done = lane.is_done
        started = None if lane.position == 0 else rng.between(created, world.anchor)
        card = BoardCard(
            id=rng.uuid(),
            board_id=board.id,
            lane_id=lane.id,
            reference=reference(board.key, counter),
            kind=kind,
            title=title,
            description=rng.maybe(
                "Acceptance criteria are on the linked document. Raise a "
                "blocker rather than working around it.",
                0.55,
            ),
            parent_id=parent.id if parent else None,
            position=positions[lane.id],
            priority=rng.weighted(
                (("LOW", 0.2), ("NORMAL", 0.45), ("HIGH", 0.25), ("CRITICAL", 0.1))
            ),
            story_points=(
                rng.pick((1, 2, 3, 5, 8, 13)) if kind in ("STORY", "EPIC") else None
            ),
            assignee_id=rng.pick(members).id if members and rng.chance(0.8) else None,
            reporter_id=owner.id,
            labels=list(rng.sample(catalog.KANBAN_LABELS, rng.integer(0, 2))),
            due_date=rng.maybe(
                (created + timedelta(days=rng.integer(5, 60))).date(), 0.5
            ),
            started_at=started,
            completed_at=rng.between(started or created, world.anchor) if done else None,
            checklist=(
                [
                    {"text": text, "done": rng.chance(0.5)}
                    for text in rng.sample(
                        ("Reviewed", "Tested", "Documented", "Deployed"), rng.integer(2, 3)
                    )
                ]
                if rng.chance(0.4)
                else None
            ),
            created_at=created,
        )
        positions[lane.id] += 1
        world.kanban_cards.append(card)
        return card

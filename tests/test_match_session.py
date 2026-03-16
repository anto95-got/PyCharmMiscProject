from __future__ import annotations

import unittest

from services.match_session import MatchSession


class MatchSessionTests(unittest.TestCase):
    def test_session_progression_and_winner_misere_rule(self) -> None:
        session = MatchSession(player_names=("J1", "J2"), initial_matches=5, max_take=3)

        self.assertTrue(session.apply_take(2))
        self.assertEqual(session.remaining, 3)
        self.assertEqual(session.current_turn, 1)
        self.assertFalse(session.finished)

        self.assertTrue(session.apply_take(3))
        self.assertTrue(session.finished)
        self.assertEqual(session.remaining, 0)
        # J2 takes the last match, so J2 loses and J1 wins.
        self.assertEqual(session.winner_index, 0)
        self.assertEqual(session.loser_index, 1)
        self.assertEqual(session.turns_played, 2)

    def test_invalid_take_does_not_change_state(self) -> None:
        session = MatchSession(player_names=("J1", "J2"), initial_matches=4, max_take=3)

        self.assertFalse(session.apply_take(0))
        self.assertFalse(session.apply_take(5))
        self.assertEqual(session.remaining, 4)
        self.assertEqual(session.current_turn, 0)
        self.assertEqual(session.turns_played, 0)


if __name__ == "__main__":
    unittest.main()

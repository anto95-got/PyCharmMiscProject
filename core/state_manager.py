from __future__ import annotations

from states.base_state import BaseState


class StateManager:
    def __init__(self, initial_state: BaseState) -> None:
        self._state = initial_state

    @property
    def state(self) -> BaseState:
        return self._state

    def change_state(self, next_state: BaseState) -> None:
        self._state.on_exit()
        self._state = next_state
        self._state.on_enter()

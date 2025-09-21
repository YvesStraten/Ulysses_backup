from pydantic import BaseModel

from ulysses.node import UlyssesGroup

class UlyssesLibrary(BaseModel):
    nodes: list[UlyssesGroup]

    def __str__(self) -> str:
        return f"Ulysses library with {len(self.nodes)} nodes"
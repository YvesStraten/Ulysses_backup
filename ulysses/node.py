from typing import Optional, Self
from enum import StrEnum
from dataclasses import dataclass
from pydantic import BaseModel, Field, model_validator

"""
Type of Node
"""
class NodeType(StrEnum):
    GROUP = "group"
    SHEET = "sheet"

"""
Base attributes that each node should have 
"""
class Node(BaseModel):
    type: NodeType
    """
    An identifier, dictated by Ulysses
    """
    identifier: str
    has_lifetime_identifier: bool = Field(alias="hasLifetimeIdentifier")
    """
    The title of the node
    """
    title: Optional[str] = None

"""
A node in the Ulysses library
"""
class LibraryNode(Node):
    """
    Parent of this node
    """
    parent: Optional["UlyssesGroup"] = Field(default=None, exclude=True)

class UlyssesSheet(LibraryNode):
    title_type: str | None = Field(alias="titleType")
    modification_date: float = Field(alias="modificationDate")
    creation_date: float = Field(alias="creationDate")
    is_material: bool = Field(alias="isMaterial")
    change_token: str | None = Field(alias="changeToken")

    """
    Get the path of this ulysses sheet that is the full path
    from the root node until this node example: Notes/Test
    """
    def get_path(self) -> str:
        titles: list[str] = []
        current = self

        while current is not None:
            if current.title:
                titles.append(current.title)

            current = current.parent

        titles.reverse()
        return "/".join(titles)

    def __str__(self) -> str:
        title = self.title if self.title else "no name"
        return f"Ulysses sheet with name {title}"

"""
A Group node in the library
"""
class UlyssesGroup(LibraryNode):
    """
    The subgroups of this group
    """
    containers: list[Self] = Field(default_factory=list)
    """
    The sheets of this group
    """
    sheets: list[UlyssesSheet] = Field(default_factory=list)

    def has_subgroups(self) -> bool:
        return len(self.containers) != 0

    def get_group_sheets(self) -> list[UlyssesSheet]:
        sheets = []

        for container in self.containers:
            sheets.extend(container.sheets)
            sheets.extend(container.get_group_sheets())

        return sheets

    """
    Set the parents of each sheet and container
    to this node if they are present in the containers
    or sheets list of this node
    """
    @model_validator(mode="after")
    def _set_parents(self) -> Self:
        for c in self.containers:
            c.parent = self
        for c in self.sheets:
            c.parent = self

        return self

"""
A decoded Ulysses sheet, obtained from a
x-callback-url
"""
class DecodedUlyssesSheet(Node):
    notes: list[str]
    keywords: list[str]
    group_name: str = Field(alias="groupName")
    text: str
    group_id: str = Field(alias="groupId")
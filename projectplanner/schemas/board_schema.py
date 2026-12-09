from typing import Literal
from pydantic import Field

from .base_schema import BaseSchema


class CreateBoardSchema(BaseSchema):
    name: str = Field(min_length=1, max_length=64)
    description: str = Field(max_length=128)
    team_id: str = Field(min_length=1)
    creation_time: str = Field(min_length=1)


class BoardIdSchema(BaseSchema):
    id: str = Field(min_length=1)


class AddTaskSchema(BaseSchema):
    title: str = Field(min_length=1, max_length=64)
    description: str = Field(max_length=128)
    board_id: str = Field(min_length=1)
    user_id: str = Field(min_length=1)
    creation_time: str = Field(min_length=1)


class UpdateTaskStatusSchema(BaseSchema):
    id: str = Field(min_length=1)

    status: Literal[
        "OPEN",
        "IN_PROGRESS",
        "COMPLETE"
    ]

from pydantic import Field
from .base_schema import BaseSchema

class CreateUserSchema(BaseSchema):
    name: str = Field(min_length=1, max_length=64)
    display_name: str = Field(min_length = 1, max_length=64)

class UserIdSchema(BaseSchema):
    id: str = Field(min_length=1)

class UpdateUserDataSchema(BaseSchema):
    name: str = Field(min_length=1, max_length=64)
    display_name: str = Field(min_length = 1, max_length=64)

class UpdateUserSchema(UserIdSchema):
    user: UpdateUserDataSchema

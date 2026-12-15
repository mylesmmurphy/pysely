from typing import Literal

from pysely import Generated, SchemaDefinition


class PersonTable:
    id: Generated[int]
    first_name: str
    last_name: str | None
    status: Literal["active", "inactive"]


class PetTable:
    id: Generated[int]
    owner_id: int
    name: str
    species: Literal["cat", "dog", "hamster"]


class DatabaseSchema(SchemaDefinition):
    person: PersonTable
    pet: PetTable

from datetime import date
from typing import Literal

from pysely import Generated, GeneratedAlways, SchemaDefinition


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
    born: date | None


class ToyTable:
    id: Generated[int]
    pet_id: int
    name: str
    price: float
    total: GeneratedAlways[float]


class DatabaseSchema(SchemaDefinition):
    person: PersonTable
    pet: PetTable
    toy: ToyTable

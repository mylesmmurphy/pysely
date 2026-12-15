from pysely import Generated, SchemaDefinition


class PersonTable:
    id: Generated[int]
    name: str


class PetTable:
    id: Generated[int]
    owner_id: int
    name: str


class DatabaseSchema(SchemaDefinition):
    person: PersonTable
    pet: PetTable

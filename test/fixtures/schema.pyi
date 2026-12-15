"""Generated from test/fixtures/schema.py; type-only. Do not edit."""

# ruff: noqa: E501, I001
# fmt: off
# mypy: disable-error-code="override, overload-overlap, overload-cannot-match"
# pyright: reportIncompatibleMethodOverride=false
# pyright: reportOverlappingOverload=false
from __future__ import annotations
from datetime import date
from typing import Literal, Generic, LiteralString, Never, TypeAlias, TypeVar, overload, Self, TypeVarTuple, NotRequired, TypedDict
from pysely import Generated, GeneratedAlways, SchemaDefinition, Dialect, Expression, ExpressionBuilder, OrderDirection, QueryPlugin, CompiledQuery, InsertResult, UpdateResult, DeleteResult
from collections.abc import Callable, Iterable, Sequence
from decimal import Decimal
from pysely.expression import ComparisonOperator, OperationExpression
from pysely.flat_row import Field, RowMapping
from pysely.schema_definition import FlatQuery, QueryCore, SchemaClient

class PersonTable:
    id: Generated[int]
    first_name: str
    last_name: str | None
    status: Literal['active', 'inactive']

class PetTable:
    id: Generated[int]
    owner_id: int
    name: str
    species: Literal['cat', 'dog', 'hamster']
    born: date | None

class ToyTable:
    id: Generated[int]
    pet_id: int
    name: str
    price: float
    total: GeneratedAlways[float]
PersonColumns: TypeAlias = Literal['person.id', 'person.first_name', 'person.last_name', 'person.status', 'id', 'first_name', 'last_name', 'status']
PersonScope: TypeAlias = Literal['person.id', 'person.first_name', 'person.last_name', 'person.status', 'first_name', 'last_name', 'status']
PetColumns: TypeAlias = Literal['pet.id', 'pet.owner_id', 'pet.name', 'pet.species', 'pet.born', 'id', 'owner_id', 'name', 'species', 'born']
PetScope: TypeAlias = Literal['pet.id', 'pet.owner_id', 'pet.name', 'pet.species', 'pet.born', 'owner_id', 'species', 'born']
ToyColumns: TypeAlias = Literal['toy.id', 'toy.pet_id', 'toy.name', 'toy.price', 'toy.total', 'id', 'pet_id', 'name', 'price', 'total']
ToyScope: TypeAlias = Literal['toy.id', 'toy.pet_id', 'toy.name', 'toy.price', 'toy.total', 'pet_id', 'price', 'total']
TableName: TypeAlias = Literal['person', 'pet', 'toy']
TableT = TypeVar('TableT')
TablesT = TypeVar('TablesT')
OtherSourcesT = TypeVar('OtherSourcesT')
MaybeT = TypeVar('MaybeT')

class _PersonSource(Generic[MaybeT]): ...

class _PetSource(Generic[MaybeT]): ...

class _ToySource(Generic[MaybeT]): ...
ColumnsT = TypeVar('ColumnsT', bound=str)
ColumnT = TypeVar('ColumnT', bound=str)
ScopeT = TypeVar('ScopeT', bound=str)
FieldsT = TypeVarTuple('FieldsT')
StarT = TypeVar('StarT', bound=str)
AliasT = TypeVar('AliasT', bound=LiteralString | Literal[''])
RestT = TypeVarTuple('RestT')
K1 = TypeVar('K1', bound=str)
K2 = TypeVar('K2', bound=str)
K3 = TypeVar('K3', bound=str)
K4 = TypeVar('K4', bound=str)
K5 = TypeVar('K5', bound=str)
K6 = TypeVar('K6', bound=str)
K7 = TypeVar('K7', bound=str)
K8 = TypeVar('K8', bound=str)
V1 = TypeVar('V1')
V2 = TypeVar('V2')
V3 = TypeVar('V3')
V4 = TypeVar('V4')
V5 = TypeVar('V5')
V6 = TypeVar('V6')
V7 = TypeVar('V7')
V8 = TypeVar('V8')

class _QueryScope(Generic[TablesT]): ...
_KindT = TypeVar('_KindT')

class _Action(Generic[_KindT]): ...

class _Write(Generic[_KindT, *FieldsT]):

    @overload
    async def execute(self: _Write[_KindT]) -> _KindT: ...

    @overload
    async def execute(self: _Write[_KindT, Field[K1, V1], *RestT]) -> list[RowMapping[Literal[''], Field[K1, V1], *RestT]]: ...

    @overload
    def compile(self: _Write[_KindT]) -> CompiledQuery[_KindT]: ...

    @overload
    def compile(self: _Write[_KindT, Field[K1, V1], *RestT]) -> CompiledQuery[list[RowMapping[Literal[''], Field[K1, V1], *RestT]]]: ...

    async def execute_take_first_or_throw(self: _Write[_KindT, Field[K1, V1], *RestT]) -> RowMapping[Literal[''], Field[K1, V1], *RestT]: ...
G0 = TypeVar('G0', bound=str)
G1 = TypeVar('G1', bound=str)
G2 = TypeVar('G2', bound=str)
G3 = TypeVar('G3', bound=str)
G4 = TypeVar('G4', bound=str)
G5 = TypeVar('G5', bound=str)
BuilderT = TypeVar('BuilderT')

class DatabaseExpressionBuilder(ExpressionBuilder[ColumnT], Generic[ColumnT, G0, G1, G2, G3, G4, G5]):

    @overload
    def __call__(self, column: G0, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: int) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G0, operator: Literal['in', 'not in'], value: list[int] | tuple[int, ...]) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G1, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: str) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G1, operator: Literal['in', 'not in'], value: list[str] | tuple[str, ...]) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G1, operator: Literal['like', 'not like'], value: str) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G2, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: Literal['active', 'inactive']) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G2, operator: Literal['in', 'not in'], value: list[Literal['active', 'inactive']] | tuple[Literal['active', 'inactive'], ...]) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G2, operator: Literal['like', 'not like'], value: str) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G3, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: Literal['cat', 'dog', 'hamster']) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G3, operator: Literal['in', 'not in'], value: list[Literal['cat', 'dog', 'hamster']] | tuple[Literal['cat', 'dog', 'hamster'], ...]) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G3, operator: Literal['like', 'not like'], value: str) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G4, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: date) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G4, operator: Literal['in', 'not in'], value: list[date] | tuple[date, ...]) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G5, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: float) -> Expression[bool]: ...

    @overload
    def __call__(self, column: G5, operator: Literal['in', 'not in'], value: list[float] | tuple[float, ...]) -> Expression[bool]: ...

    @overload
    def __call__(self, column: ColumnT, operator: Literal['is', 'is not'], value: None) -> Expression[bool]: ...

class _Predicates(Generic[BuilderT, ColumnT, G0, G1, G2, G3, G4, G5]):

    @overload
    def where(self, column: G0, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: int) -> Self: ...

    @overload
    def where(self, column: G0, operator: Literal['in', 'not in'], value: list[int] | tuple[int, ...]) -> Self: ...

    @overload
    def where(self, column: G1, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: str) -> Self: ...

    @overload
    def where(self, column: G1, operator: Literal['in', 'not in'], value: list[str] | tuple[str, ...]) -> Self: ...

    @overload
    def where(self, column: G1, operator: Literal['like', 'not like'], value: str) -> Self: ...

    @overload
    def where(self, column: G2, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: Literal['active', 'inactive']) -> Self: ...

    @overload
    def where(self, column: G2, operator: Literal['in', 'not in'], value: list[Literal['active', 'inactive']] | tuple[Literal['active', 'inactive'], ...]) -> Self: ...

    @overload
    def where(self, column: G2, operator: Literal['like', 'not like'], value: str) -> Self: ...

    @overload
    def where(self, column: G3, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: Literal['cat', 'dog', 'hamster']) -> Self: ...

    @overload
    def where(self, column: G3, operator: Literal['in', 'not in'], value: list[Literal['cat', 'dog', 'hamster']] | tuple[Literal['cat', 'dog', 'hamster'], ...]) -> Self: ...

    @overload
    def where(self, column: G3, operator: Literal['like', 'not like'], value: str) -> Self: ...

    @overload
    def where(self, column: G4, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: date) -> Self: ...

    @overload
    def where(self, column: G4, operator: Literal['in', 'not in'], value: list[date] | tuple[date, ...]) -> Self: ...

    @overload
    def where(self, column: G5, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: float) -> Self: ...

    @overload
    def where(self, column: G5, operator: Literal['in', 'not in'], value: list[float] | tuple[float, ...]) -> Self: ...

    @overload
    def where(self, column: ColumnT, operator: Literal['is', 'is not'], value: None) -> Self: ...

    @overload
    def where(self, column: Callable[[BuilderT], Expression[bool]]) -> Self: ...

    def having(self, column: Callable[[BuilderT], Expression[bool]]) -> Self: ...

class _WriteWhere(_Action[_KindT], Generic[_KindT, BuilderT, ColumnT, G0, G1, G2, G3, G4, G5]):

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G0, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: int) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G0, operator: Literal['in', 'not in'], value: list[int] | tuple[int, ...]) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G1, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: str) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G1, operator: Literal['in', 'not in'], value: list[str] | tuple[str, ...]) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G1, operator: Literal['like', 'not like'], value: str) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G2, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: Literal['active', 'inactive']) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G2, operator: Literal['in', 'not in'], value: list[Literal['active', 'inactive']] | tuple[Literal['active', 'inactive'], ...]) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G2, operator: Literal['like', 'not like'], value: str) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G3, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: Literal['cat', 'dog', 'hamster']) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G3, operator: Literal['in', 'not in'], value: list[Literal['cat', 'dog', 'hamster']] | tuple[Literal['cat', 'dog', 'hamster'], ...]) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G3, operator: Literal['like', 'not like'], value: str) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G4, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: date) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G4, operator: Literal['in', 'not in'], value: list[date] | tuple[date, ...]) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G5, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: float) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: G5, operator: Literal['in', 'not in'], value: list[float] | tuple[float, ...]) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: ColumnT, operator: Literal['is', 'is not'], value: None) -> BuilderT: ...

    @overload
    def __call__(self: _Action[UpdateResult] | _Action[DeleteResult], expression: Expression[bool]) -> BuilderT: ...

class _Derived(FlatQuery[str, StarT, *FieldsT], Generic[StarT, *FieldsT]):

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], *RestT], column: K1, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: V1) -> _Derived[StarT, Field[K1, V1], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], *RestT], column: K1, operator: Literal['is', 'is not'], value: None) -> _Derived[StarT, Field[K1, V1], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], *RestT], column: K1, operator: Literal['in', 'not in'], value: list[V1] | tuple[V1, ...]) -> _Derived[StarT, Field[K1, V1], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], *RestT], column: K2, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: V2) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], *RestT], column: K2, operator: Literal['is', 'is not'], value: None) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], *RestT], column: K2, operator: Literal['in', 'not in'], value: list[V2] | tuple[V2, ...]) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT], column: K3, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: V3) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT], column: K3, operator: Literal['is', 'is not'], value: None) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT], column: K3, operator: Literal['in', 'not in'], value: list[V3] | tuple[V3, ...]) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT], column: K4, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: V4) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT], column: K4, operator: Literal['is', 'is not'], value: None) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT], column: K4, operator: Literal['in', 'not in'], value: list[V4] | tuple[V4, ...]) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT], column: K5, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: V5) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT], column: K5, operator: Literal['is', 'is not'], value: None) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT], column: K5, operator: Literal['in', 'not in'], value: list[V5] | tuple[V5, ...]) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT], column: K6, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: V6) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT], column: K6, operator: Literal['is', 'is not'], value: None) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT], column: K6, operator: Literal['in', 'not in'], value: list[V6] | tuple[V6, ...]) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT], column: K7, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: V7) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT], column: K7, operator: Literal['is', 'is not'], value: None) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT], column: K7, operator: Literal['in', 'not in'], value: list[V7] | tuple[V7, ...]) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT], column: K8, operator: Literal['=', '!=', '<>', '<', '<=', '>', '>='], value: V8) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT], column: K8, operator: Literal['is', 'is not'], value: None) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT]: ...

    @overload
    def where(self: _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT], column: K8, operator: Literal['in', 'not in'], value: list[V8] | tuple[V8, ...]) -> _Derived[StarT, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT]: ...

class _Projection(QueryCore[ColumnT, StarT, *FieldsT], Generic[ColumnT, StarT, *FieldsT]):

    def as_cte(self, name: str) -> _Derived[StarT, *FieldsT]: ...

    def as_subquery(self, name: str) -> _Derived[StarT, *FieldsT]: ...

class DatabaseQuery(_Predicates[DatabaseExpressionBuilder[ColumnT, G0, G1, G2, G3, G4, G5], ColumnT, G0, G1, G2, G3, G4, G5], _QueryScope[TablesT], _Projection[ColumnT, StarT, *FieldsT], Generic[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, *FieldsT]):

    @overload
    def select(self: _QueryScope[OtherSourcesT | _PersonSource[MaybeT]], selections: Literal['person.id']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['id'], int | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _PersonSource[MaybeT]], selections: Literal['person.first_name', 'first_name']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['first_name'], str | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _PersonSource[MaybeT]], selections: Literal['person.last_name', 'last_name']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['last_name'], str | None], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _PersonSource[MaybeT]], selections: Literal['person.status', 'status']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['status'], Literal['active', 'inactive'] | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _PetSource[MaybeT]], selections: Literal['pet.id']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['id'], int | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _PetSource[MaybeT]], selections: Literal['pet.owner_id', 'owner_id']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['owner_id'], int | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _PetSource[MaybeT]], selections: Literal['pet.name']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['name'], str | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _PetSource[MaybeT]], selections: Literal['pet.species', 'species']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['species'], Literal['cat', 'dog', 'hamster'] | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _PetSource[MaybeT]], selections: Literal['pet.born', 'born']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['born'], date | None], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _ToySource[MaybeT]], selections: Literal['toy.id']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['id'], int | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _ToySource[MaybeT]], selections: Literal['toy.pet_id', 'pet_id']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['pet_id'], int | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _ToySource[MaybeT]], selections: Literal['toy.name']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['name'], str | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _ToySource[MaybeT]], selections: Literal['toy.price', 'price']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['price'], float | MaybeT], *FieldsT]: ...

    @overload
    def select(self: _QueryScope[OtherSourcesT | _ToySource[MaybeT]], selections: Literal['toy.total', 'total']) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[Literal['total'], float | MaybeT], *FieldsT]: ...

    @overload
    def select(self, selections: ColumnT | Sequence[ColumnT]) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[str, object], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _PersonSource[MaybeT]], source: Literal['person.id'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, int | MaybeT], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _PersonSource[MaybeT]], source: Literal['person.first_name', 'first_name'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, str | MaybeT], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _PersonSource[MaybeT]], source: Literal['person.last_name', 'last_name'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, str | None], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _PersonSource[MaybeT]], source: Literal['person.status', 'status'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, Literal['active', 'inactive'] | MaybeT], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _PetSource[MaybeT]], source: Literal['pet.id', 'pet.owner_id', 'owner_id'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, int | MaybeT], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _PetSource[MaybeT]], source: Literal['pet.name'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, str | MaybeT], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _PetSource[MaybeT]], source: Literal['pet.species', 'species'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, Literal['cat', 'dog', 'hamster'] | MaybeT], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _PetSource[MaybeT]], source: Literal['pet.born', 'born'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, date | None], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _ToySource[MaybeT]], source: Literal['toy.id', 'toy.pet_id', 'pet_id'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, int | MaybeT], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _ToySource[MaybeT]], source: Literal['toy.name'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, str | MaybeT], *FieldsT]: ...

    @overload
    def select_as(self: _QueryScope[OtherSourcesT | _ToySource[MaybeT]], source: Literal['toy.price', 'price', 'toy.total', 'total'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, float | MaybeT], *FieldsT]: ...

    @overload
    def select_as(self, source: ColumnT, alias: str) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[str, object], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['count'], column: ColumnT | Literal['*'], alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, int], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: G0, alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, int | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['sum'], column: G0, alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, int | Decimal | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['avg'], column: G0, alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, float | Decimal | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: G1, alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, str | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: G2, alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, Literal['active', 'inactive'] | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: G3, alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, Literal['cat', 'dog', 'hamster'] | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: G4, alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, date | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: G5, alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, float | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['sum'], column: G5, alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, float | Decimal | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['avg'], column: G5, alias: AliasT) -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[AliasT, float | Decimal | None], *FieldsT]: ...

    @overload
    def order_by(self, column: ColumnT, direction: OrderDirection='asc') -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, *FieldsT]: ...

    @overload
    def order_by(self: DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], *RestT], column: K1, direction: OrderDirection='asc') -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], *RestT]: ...

    @overload
    def order_by(self: DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], *RestT], column: K2, direction: OrderDirection='asc') -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], *RestT]: ...

    @overload
    def order_by(self: DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT], column: K3, direction: OrderDirection='asc') -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT]: ...

    @overload
    def order_by(self: DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT], column: K4, direction: OrderDirection='asc') -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT]: ...

    @overload
    def order_by(self: DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT], column: K5, direction: OrderDirection='asc') -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT]: ...

    @overload
    def order_by(self: DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT], column: K6, direction: OrderDirection='asc') -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT]: ...

    @overload
    def order_by(self: DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT], column: K7, direction: OrderDirection='asc') -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT]: ...

    @overload
    def order_by(self: DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT], column: K8, direction: OrderDirection='asc') -> DatabaseQuery[TablesT, ColumnT, StarT, G0, G1, G2, G3, G4, G5, Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT]: ...

    @overload
    def inner_join(self, table: Literal['person'], left: ColumnT | PersonScope, right: ColumnT | PersonScope) -> DatabaseQuery[TablesT | _PersonSource[Never], ColumnT | PersonScope, StarT, G0 | Literal['person.id'], G1 | Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], G2 | Literal['person.status', 'status'], G3, G4, G5, *FieldsT]: ...

    @overload
    def inner_join(self, table: Literal['pet'], left: ColumnT | PetScope, right: ColumnT | PetScope) -> DatabaseQuery[TablesT | _PetSource[Never], ColumnT | PetScope, StarT, G0 | Literal['pet.id', 'pet.owner_id', 'owner_id'], G1 | Literal['pet.name'], G2, G3 | Literal['pet.species', 'species'], G4 | Literal['pet.born', 'born'], G5, *FieldsT]: ...

    @overload
    def inner_join(self, table: Literal['toy'], left: ColumnT | ToyScope, right: ColumnT | ToyScope) -> DatabaseQuery[TablesT | _ToySource[Never], ColumnT | ToyScope, StarT, G0 | Literal['toy.id', 'toy.pet_id', 'pet_id'], G1 | Literal['toy.name'], G2, G3, G4, G5 | Literal['toy.price', 'price', 'toy.total', 'total'], *FieldsT]: ...

    @overload
    def left_join(self, table: Literal['person'], left: ColumnT | PersonScope, right: ColumnT | PersonScope) -> DatabaseQuery[TablesT | _PersonSource[None], ColumnT | PersonScope, StarT, G0 | Literal['person.id'], G1 | Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], G2 | Literal['person.status', 'status'], G3, G4, G5, *FieldsT]: ...

    @overload
    def left_join(self, table: Literal['pet'], left: ColumnT | PetScope, right: ColumnT | PetScope) -> DatabaseQuery[TablesT | _PetSource[None], ColumnT | PetScope, StarT, G0 | Literal['pet.id', 'pet.owner_id', 'owner_id'], G1 | Literal['pet.name'], G2, G3 | Literal['pet.species', 'species'], G4 | Literal['pet.born', 'born'], G5, *FieldsT]: ...

    @overload
    def left_join(self, table: Literal['toy'], left: ColumnT | ToyScope, right: ColumnT | ToyScope) -> DatabaseQuery[TablesT | _ToySource[None], ColumnT | ToyScope, StarT, G0 | Literal['toy.id', 'toy.pet_id', 'pet_id'], G1 | Literal['toy.name'], G2, G3, G4, G5 | Literal['toy.price', 'price', 'toy.total', 'total'], *FieldsT]: ...

    @overload
    def right_join(self, table: Literal['person'], left: ColumnT | PersonScope, right: ColumnT | PersonScope) -> DatabaseQuery[TablesT | _PersonSource[Never], ColumnT | PersonScope, Literal['*'], G0 | Literal['person.id'], G1 | Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], G2 | Literal['person.status', 'status'], G3, G4, G5, *FieldsT]: ...

    @overload
    def right_join(self, table: Literal['pet'], left: ColumnT | PetScope, right: ColumnT | PetScope) -> DatabaseQuery[TablesT | _PetSource[Never], ColumnT | PetScope, Literal['*'], G0 | Literal['pet.id', 'pet.owner_id', 'owner_id'], G1 | Literal['pet.name'], G2, G3 | Literal['pet.species', 'species'], G4 | Literal['pet.born', 'born'], G5, *FieldsT]: ...

    @overload
    def right_join(self, table: Literal['toy'], left: ColumnT | ToyScope, right: ColumnT | ToyScope) -> DatabaseQuery[TablesT | _ToySource[Never], ColumnT | ToyScope, Literal['*'], G0 | Literal['toy.id', 'toy.pet_id', 'pet_id'], G1 | Literal['toy.name'], G2, G3, G4, G5 | Literal['toy.price', 'price', 'toy.total', 'total'], *FieldsT]: ...

    @overload
    def full_join(self, table: Literal['person'], left: ColumnT | PersonScope, right: ColumnT | PersonScope) -> DatabaseQuery[TablesT | _PersonSource[None], ColumnT | PersonScope, Literal['*'], G0 | Literal['person.id'], G1 | Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], G2 | Literal['person.status', 'status'], G3, G4, G5, *FieldsT]: ...

    @overload
    def full_join(self, table: Literal['pet'], left: ColumnT | PetScope, right: ColumnT | PetScope) -> DatabaseQuery[TablesT | _PetSource[None], ColumnT | PetScope, Literal['*'], G0 | Literal['pet.id', 'pet.owner_id', 'owner_id'], G1 | Literal['pet.name'], G2, G3 | Literal['pet.species', 'species'], G4 | Literal['pet.born', 'born'], G5, *FieldsT]: ...

    @overload
    def full_join(self, table: Literal['toy'], left: ColumnT | ToyScope, right: ColumnT | ToyScope) -> DatabaseQuery[TablesT | _ToySource[None], ColumnT | ToyScope, Literal['*'], G0 | Literal['toy.id', 'toy.pet_id', 'pet_id'], G1 | Literal['toy.name'], G2, G3, G4, G5 | Literal['toy.price', 'price', 'toy.total', 'total'], *FieldsT]: ...

class SingleTableQuery(_Projection[ColumnsT, Literal[''], *FieldsT], Generic[TableT, ColumnsT, ScopeT, G0, G1, G2, G3, G4, G5, *FieldsT]):

    @overload
    def inner_join(self, table: Literal['person'], left: ScopeT | PersonScope, right: ScopeT | PersonScope) -> DatabaseQuery[TableT | _PersonSource[Never], ScopeT | PersonScope, Literal[''], G0 | Literal['person.id'], G1 | Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], G2 | Literal['person.status', 'status'], G3, G4, G5, *FieldsT]: ...

    @overload
    def inner_join(self, table: Literal['pet'], left: ScopeT | PetScope, right: ScopeT | PetScope) -> DatabaseQuery[TableT | _PetSource[Never], ScopeT | PetScope, Literal[''], G0 | Literal['pet.id', 'pet.owner_id', 'owner_id'], G1 | Literal['pet.name'], G2, G3 | Literal['pet.species', 'species'], G4 | Literal['pet.born', 'born'], G5, *FieldsT]: ...

    @overload
    def inner_join(self, table: Literal['toy'], left: ScopeT | ToyScope, right: ScopeT | ToyScope) -> DatabaseQuery[TableT | _ToySource[Never], ScopeT | ToyScope, Literal[''], G0 | Literal['toy.id', 'toy.pet_id', 'pet_id'], G1 | Literal['toy.name'], G2, G3, G4, G5 | Literal['toy.price', 'price', 'toy.total', 'total'], *FieldsT]: ...

    @overload
    def left_join(self, table: Literal['person'], left: ScopeT | PersonScope, right: ScopeT | PersonScope) -> DatabaseQuery[TableT | _PersonSource[None], ScopeT | PersonScope, Literal[''], G0 | Literal['person.id'], G1 | Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], G2 | Literal['person.status', 'status'], G3, G4, G5, *FieldsT]: ...

    @overload
    def left_join(self, table: Literal['pet'], left: ScopeT | PetScope, right: ScopeT | PetScope) -> DatabaseQuery[TableT | _PetSource[None], ScopeT | PetScope, Literal[''], G0 | Literal['pet.id', 'pet.owner_id', 'owner_id'], G1 | Literal['pet.name'], G2, G3 | Literal['pet.species', 'species'], G4 | Literal['pet.born', 'born'], G5, *FieldsT]: ...

    @overload
    def left_join(self, table: Literal['toy'], left: ScopeT | ToyScope, right: ScopeT | ToyScope) -> DatabaseQuery[TableT | _ToySource[None], ScopeT | ToyScope, Literal[''], G0 | Literal['toy.id', 'toy.pet_id', 'pet_id'], G1 | Literal['toy.name'], G2, G3, G4, G5 | Literal['toy.price', 'price', 'toy.total', 'total'], *FieldsT]: ...

    @overload
    def right_join(self, table: Literal['person'], left: ScopeT | PersonScope, right: ScopeT | PersonScope) -> DatabaseQuery[TableT | _PersonSource[Never], ScopeT | PersonScope, Literal['*'], G0 | Literal['person.id'], G1 | Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], G2 | Literal['person.status', 'status'], G3, G4, G5, *FieldsT]: ...

    @overload
    def right_join(self, table: Literal['pet'], left: ScopeT | PetScope, right: ScopeT | PetScope) -> DatabaseQuery[TableT | _PetSource[Never], ScopeT | PetScope, Literal['*'], G0 | Literal['pet.id', 'pet.owner_id', 'owner_id'], G1 | Literal['pet.name'], G2, G3 | Literal['pet.species', 'species'], G4 | Literal['pet.born', 'born'], G5, *FieldsT]: ...

    @overload
    def right_join(self, table: Literal['toy'], left: ScopeT | ToyScope, right: ScopeT | ToyScope) -> DatabaseQuery[TableT | _ToySource[Never], ScopeT | ToyScope, Literal['*'], G0 | Literal['toy.id', 'toy.pet_id', 'pet_id'], G1 | Literal['toy.name'], G2, G3, G4, G5 | Literal['toy.price', 'price', 'toy.total', 'total'], *FieldsT]: ...

    @overload
    def full_join(self, table: Literal['person'], left: ScopeT | PersonScope, right: ScopeT | PersonScope) -> DatabaseQuery[TableT | _PersonSource[None], ScopeT | PersonScope, Literal['*'], G0 | Literal['person.id'], G1 | Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], G2 | Literal['person.status', 'status'], G3, G4, G5, *FieldsT]: ...

    @overload
    def full_join(self, table: Literal['pet'], left: ScopeT | PetScope, right: ScopeT | PetScope) -> DatabaseQuery[TableT | _PetSource[None], ScopeT | PetScope, Literal['*'], G0 | Literal['pet.id', 'pet.owner_id', 'owner_id'], G1 | Literal['pet.name'], G2, G3 | Literal['pet.species', 'species'], G4 | Literal['pet.born', 'born'], G5, *FieldsT]: ...

    @overload
    def full_join(self, table: Literal['toy'], left: ScopeT | ToyScope, right: ScopeT | ToyScope) -> DatabaseQuery[TableT | _ToySource[None], ScopeT | ToyScope, Literal['*'], G0 | Literal['toy.id', 'toy.pet_id', 'pet_id'], G1 | Literal['toy.name'], G2, G3, G4, G5 | Literal['toy.price', 'price', 'toy.total', 'total'], *FieldsT]: ...

class PersonQuery(_Predicates[DatabaseExpressionBuilder[PersonColumns, Literal['person.id', 'id'], Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], Literal['person.status', 'status'], Never, Never, Never], PersonColumns, Literal['person.id', 'id'], Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], Literal['person.status', 'status'], Never, Never, Never], SingleTableQuery[_PersonSource[Never], PersonColumns, PersonScope, Literal['person.id'], Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], Literal['person.status', 'status'], Never, Never, Never, *FieldsT], Generic[*FieldsT,]):

    @overload
    def select(self, selections: Literal['person.id', 'id']) -> PersonQuery[Field[Literal['id'], int], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['person.first_name', 'first_name']) -> PersonQuery[Field[Literal['first_name'], str], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['person.last_name', 'last_name']) -> PersonQuery[Field[Literal['last_name'], str | None], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['person.status', 'status']) -> PersonQuery[Field[Literal['status'], Literal['active', 'inactive']], *FieldsT]: ...

    @overload
    def select(self, selections: PersonColumns | Sequence[PersonColumns]) -> PersonQuery[Field[str, object], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['person.id', 'id'], alias: AliasT) -> PersonQuery[Field[AliasT, int], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['person.first_name', 'first_name'], alias: AliasT) -> PersonQuery[Field[AliasT, str], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['person.last_name', 'last_name'], alias: AliasT) -> PersonQuery[Field[AliasT, str | None], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['person.status', 'status'], alias: AliasT) -> PersonQuery[Field[AliasT, Literal['active', 'inactive']], *FieldsT]: ...

    @overload
    def select_as(self, source: PersonColumns, alias: str) -> PersonQuery[Field[str, object], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['count'], column: PersonColumns | Literal['*'], alias: AliasT) -> PersonQuery[Field[AliasT, int], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: Literal['person.id', 'id'], alias: AliasT) -> PersonQuery[Field[AliasT, int | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['sum'], column: Literal['person.id', 'id'], alias: AliasT) -> PersonQuery[Field[AliasT, int | Decimal | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['avg'], column: Literal['person.id', 'id'], alias: AliasT) -> PersonQuery[Field[AliasT, float | Decimal | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], alias: AliasT) -> PersonQuery[Field[AliasT, str | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: Literal['person.status', 'status'], alias: AliasT) -> PersonQuery[Field[AliasT, Literal['active', 'inactive'] | None], *FieldsT]: ...

    @overload
    def order_by(self, column: PersonColumns, direction: OrderDirection='asc') -> PersonQuery[*FieldsT,]: ...

    @overload
    def order_by(self: PersonQuery[Field[K1, V1], *RestT], column: K1, direction: OrderDirection='asc') -> PersonQuery[Field[K1, V1], *RestT]: ...

    @overload
    def order_by(self: PersonQuery[Field[K1, V1], Field[K2, V2], *RestT], column: K2, direction: OrderDirection='asc') -> PersonQuery[Field[K1, V1], Field[K2, V2], *RestT]: ...

    @overload
    def order_by(self: PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT], column: K3, direction: OrderDirection='asc') -> PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT]: ...

    @overload
    def order_by(self: PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT], column: K4, direction: OrderDirection='asc') -> PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT]: ...

    @overload
    def order_by(self: PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT], column: K5, direction: OrderDirection='asc') -> PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT]: ...

    @overload
    def order_by(self: PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT], column: K6, direction: OrderDirection='asc') -> PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT]: ...

    @overload
    def order_by(self: PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT], column: K7, direction: OrderDirection='asc') -> PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT]: ...

    @overload
    def order_by(self: PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT], column: K8, direction: OrderDirection='asc') -> PersonQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT]: ...

class PersonInsert(TypedDict, closed=True):
    id: NotRequired[int]
    first_name: str
    last_name: NotRequired[str | None]
    status: Literal['active', 'inactive']

class PersonUpdate(TypedDict, closed=True, total=False):
    id: int
    first_name: str
    last_name: str | None
    status: Literal['active', 'inactive']

class _PersonWrite(_Write[_KindT, *FieldsT], Generic[_KindT, *FieldsT]):

    def values(self: _PersonWrite[InsertResult, *FieldsT], values: PersonInsert) -> _PersonWrite[InsertResult, *FieldsT]: ...

    def values_many(self: _PersonWrite[InsertResult, *FieldsT], rows: Iterable[PersonInsert]) -> _PersonWrite[InsertResult, *FieldsT]: ...

    def on_conflict(self: _PersonWrite[InsertResult, *FieldsT], column: Literal['id', 'first_name', 'last_name', 'status'], *, update: Sequence[Literal['id', 'first_name', 'last_name', 'status']]=()) -> _PersonWrite[InsertResult, *FieldsT]: ...

    def set(self: _PersonWrite[UpdateResult, *FieldsT], values: PersonUpdate) -> _PersonWrite[UpdateResult, *FieldsT]: ...
    where: _WriteWhere[_KindT, _PersonWrite[_KindT, *FieldsT], PersonColumns, Literal['person.id', 'id'], Literal['person.first_name', 'first_name', 'person.last_name', 'last_name'], Literal['person.status', 'status'], Never, Never, Never]

    def where_ref(self: _PersonWrite[UpdateResult, *FieldsT] | _PersonWrite[DeleteResult, *FieldsT], left: PersonColumns | OperationExpression, operator: ComparisonOperator, right: PersonColumns | OperationExpression) -> _PersonWrite[_KindT, *FieldsT]: ...

    @overload
    def returning(self, column: Literal['person.id', 'id'], /) -> _PersonWrite[_KindT, Field[Literal['id'], int], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['person.first_name', 'first_name'], /) -> _PersonWrite[_KindT, Field[Literal['first_name'], str], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['person.last_name', 'last_name'], /) -> _PersonWrite[_KindT, Field[Literal['last_name'], str | None], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['person.status', 'status'], /) -> _PersonWrite[_KindT, Field[Literal['status'], Literal['active', 'inactive']], *FieldsT]: ...

    @overload
    def returning(self, first: PersonColumns | list[PersonColumns] | tuple[PersonColumns, ...] | OperationExpression, /, *rest: PersonColumns | list[PersonColumns] | tuple[PersonColumns, ...] | OperationExpression) -> _PersonWrite[_KindT, Field[str, object], *FieldsT]: ...

class PetQuery(_Predicates[DatabaseExpressionBuilder[PetColumns, Literal['pet.id', 'id', 'pet.owner_id', 'owner_id'], Literal['pet.name', 'name'], Never, Literal['pet.species', 'species'], Literal['pet.born', 'born'], Never], PetColumns, Literal['pet.id', 'id', 'pet.owner_id', 'owner_id'], Literal['pet.name', 'name'], Never, Literal['pet.species', 'species'], Literal['pet.born', 'born'], Never], SingleTableQuery[_PetSource[Never], PetColumns, PetScope, Literal['pet.id', 'pet.owner_id', 'owner_id'], Literal['pet.name'], Never, Literal['pet.species', 'species'], Literal['pet.born', 'born'], Never, *FieldsT], Generic[*FieldsT,]):

    @overload
    def select(self, selections: Literal['pet.id', 'id']) -> PetQuery[Field[Literal['id'], int], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['pet.owner_id', 'owner_id']) -> PetQuery[Field[Literal['owner_id'], int], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['pet.name', 'name']) -> PetQuery[Field[Literal['name'], str], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['pet.species', 'species']) -> PetQuery[Field[Literal['species'], Literal['cat', 'dog', 'hamster']], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['pet.born', 'born']) -> PetQuery[Field[Literal['born'], date | None], *FieldsT]: ...

    @overload
    def select(self, selections: PetColumns | Sequence[PetColumns]) -> PetQuery[Field[str, object], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['pet.id', 'id', 'pet.owner_id', 'owner_id'], alias: AliasT) -> PetQuery[Field[AliasT, int], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['pet.name', 'name'], alias: AliasT) -> PetQuery[Field[AliasT, str], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['pet.species', 'species'], alias: AliasT) -> PetQuery[Field[AliasT, Literal['cat', 'dog', 'hamster']], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['pet.born', 'born'], alias: AliasT) -> PetQuery[Field[AliasT, date | None], *FieldsT]: ...

    @overload
    def select_as(self, source: PetColumns, alias: str) -> PetQuery[Field[str, object], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['count'], column: PetColumns | Literal['*'], alias: AliasT) -> PetQuery[Field[AliasT, int], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: Literal['pet.id', 'id', 'pet.owner_id', 'owner_id'], alias: AliasT) -> PetQuery[Field[AliasT, int | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['sum'], column: Literal['pet.id', 'id', 'pet.owner_id', 'owner_id'], alias: AliasT) -> PetQuery[Field[AliasT, int | Decimal | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['avg'], column: Literal['pet.id', 'id', 'pet.owner_id', 'owner_id'], alias: AliasT) -> PetQuery[Field[AliasT, float | Decimal | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: Literal['pet.name', 'name'], alias: AliasT) -> PetQuery[Field[AliasT, str | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: Literal['pet.species', 'species'], alias: AliasT) -> PetQuery[Field[AliasT, Literal['cat', 'dog', 'hamster'] | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: Literal['pet.born', 'born'], alias: AliasT) -> PetQuery[Field[AliasT, date | None], *FieldsT]: ...

    @overload
    def order_by(self, column: PetColumns, direction: OrderDirection='asc') -> PetQuery[*FieldsT,]: ...

    @overload
    def order_by(self: PetQuery[Field[K1, V1], *RestT], column: K1, direction: OrderDirection='asc') -> PetQuery[Field[K1, V1], *RestT]: ...

    @overload
    def order_by(self: PetQuery[Field[K1, V1], Field[K2, V2], *RestT], column: K2, direction: OrderDirection='asc') -> PetQuery[Field[K1, V1], Field[K2, V2], *RestT]: ...

    @overload
    def order_by(self: PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT], column: K3, direction: OrderDirection='asc') -> PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT]: ...

    @overload
    def order_by(self: PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT], column: K4, direction: OrderDirection='asc') -> PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT]: ...

    @overload
    def order_by(self: PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT], column: K5, direction: OrderDirection='asc') -> PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT]: ...

    @overload
    def order_by(self: PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT], column: K6, direction: OrderDirection='asc') -> PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT]: ...

    @overload
    def order_by(self: PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT], column: K7, direction: OrderDirection='asc') -> PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT]: ...

    @overload
    def order_by(self: PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT], column: K8, direction: OrderDirection='asc') -> PetQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT]: ...

class PetInsert(TypedDict, closed=True):
    id: NotRequired[int]
    owner_id: int
    name: str
    species: Literal['cat', 'dog', 'hamster']
    born: NotRequired[date | None]

class PetUpdate(TypedDict, closed=True, total=False):
    id: int
    owner_id: int
    name: str
    species: Literal['cat', 'dog', 'hamster']
    born: date | None

class _PetWrite(_Write[_KindT, *FieldsT], Generic[_KindT, *FieldsT]):

    def values(self: _PetWrite[InsertResult, *FieldsT], values: PetInsert) -> _PetWrite[InsertResult, *FieldsT]: ...

    def values_many(self: _PetWrite[InsertResult, *FieldsT], rows: Iterable[PetInsert]) -> _PetWrite[InsertResult, *FieldsT]: ...

    def on_conflict(self: _PetWrite[InsertResult, *FieldsT], column: Literal['id', 'owner_id', 'name', 'species', 'born'], *, update: Sequence[Literal['id', 'owner_id', 'name', 'species', 'born']]=()) -> _PetWrite[InsertResult, *FieldsT]: ...

    def set(self: _PetWrite[UpdateResult, *FieldsT], values: PetUpdate) -> _PetWrite[UpdateResult, *FieldsT]: ...
    where: _WriteWhere[_KindT, _PetWrite[_KindT, *FieldsT], PetColumns, Literal['pet.id', 'id', 'pet.owner_id', 'owner_id'], Literal['pet.name', 'name'], Never, Literal['pet.species', 'species'], Literal['pet.born', 'born'], Never]

    def where_ref(self: _PetWrite[UpdateResult, *FieldsT] | _PetWrite[DeleteResult, *FieldsT], left: PetColumns | OperationExpression, operator: ComparisonOperator, right: PetColumns | OperationExpression) -> _PetWrite[_KindT, *FieldsT]: ...

    @overload
    def returning(self, column: Literal['pet.id', 'id'], /) -> _PetWrite[_KindT, Field[Literal['id'], int], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['pet.owner_id', 'owner_id'], /) -> _PetWrite[_KindT, Field[Literal['owner_id'], int], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['pet.name', 'name'], /) -> _PetWrite[_KindT, Field[Literal['name'], str], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['pet.species', 'species'], /) -> _PetWrite[_KindT, Field[Literal['species'], Literal['cat', 'dog', 'hamster']], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['pet.born', 'born'], /) -> _PetWrite[_KindT, Field[Literal['born'], date | None], *FieldsT]: ...

    @overload
    def returning(self, first: PetColumns | list[PetColumns] | tuple[PetColumns, ...] | OperationExpression, /, *rest: PetColumns | list[PetColumns] | tuple[PetColumns, ...] | OperationExpression) -> _PetWrite[_KindT, Field[str, object], *FieldsT]: ...

class ToyQuery(_Predicates[DatabaseExpressionBuilder[ToyColumns, Literal['toy.id', 'id', 'toy.pet_id', 'pet_id'], Literal['toy.name', 'name'], Never, Never, Never, Literal['toy.price', 'price', 'toy.total', 'total']], ToyColumns, Literal['toy.id', 'id', 'toy.pet_id', 'pet_id'], Literal['toy.name', 'name'], Never, Never, Never, Literal['toy.price', 'price', 'toy.total', 'total']], SingleTableQuery[_ToySource[Never], ToyColumns, ToyScope, Literal['toy.id', 'toy.pet_id', 'pet_id'], Literal['toy.name'], Never, Never, Never, Literal['toy.price', 'price', 'toy.total', 'total'], *FieldsT], Generic[*FieldsT,]):

    @overload
    def select(self, selections: Literal['toy.id', 'id']) -> ToyQuery[Field[Literal['id'], int], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['toy.pet_id', 'pet_id']) -> ToyQuery[Field[Literal['pet_id'], int], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['toy.name', 'name']) -> ToyQuery[Field[Literal['name'], str], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['toy.price', 'price']) -> ToyQuery[Field[Literal['price'], float], *FieldsT]: ...

    @overload
    def select(self, selections: Literal['toy.total', 'total']) -> ToyQuery[Field[Literal['total'], float], *FieldsT]: ...

    @overload
    def select(self, selections: ToyColumns | Sequence[ToyColumns]) -> ToyQuery[Field[str, object], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['toy.id', 'id', 'toy.pet_id', 'pet_id'], alias: AliasT) -> ToyQuery[Field[AliasT, int], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['toy.name', 'name'], alias: AliasT) -> ToyQuery[Field[AliasT, str], *FieldsT]: ...

    @overload
    def select_as(self, source: Literal['toy.price', 'price', 'toy.total', 'total'], alias: AliasT) -> ToyQuery[Field[AliasT, float], *FieldsT]: ...

    @overload
    def select_as(self, source: ToyColumns, alias: str) -> ToyQuery[Field[str, object], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['count'], column: ToyColumns | Literal['*'], alias: AliasT) -> ToyQuery[Field[AliasT, int], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: Literal['toy.id', 'id', 'toy.pet_id', 'pet_id'], alias: AliasT) -> ToyQuery[Field[AliasT, int | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['sum'], column: Literal['toy.id', 'id', 'toy.pet_id', 'pet_id'], alias: AliasT) -> ToyQuery[Field[AliasT, int | Decimal | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['avg'], column: Literal['toy.id', 'id', 'toy.pet_id', 'pet_id'], alias: AliasT) -> ToyQuery[Field[AliasT, float | Decimal | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: Literal['toy.name', 'name'], alias: AliasT) -> ToyQuery[Field[AliasT, str | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['min', 'max'], column: Literal['toy.price', 'price', 'toy.total', 'total'], alias: AliasT) -> ToyQuery[Field[AliasT, float | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['sum'], column: Literal['toy.price', 'price', 'toy.total', 'total'], alias: AliasT) -> ToyQuery[Field[AliasT, float | Decimal | None], *FieldsT]: ...

    @overload
    def aggregate(self, function: Literal['avg'], column: Literal['toy.price', 'price', 'toy.total', 'total'], alias: AliasT) -> ToyQuery[Field[AliasT, float | Decimal | None], *FieldsT]: ...

    @overload
    def order_by(self, column: ToyColumns, direction: OrderDirection='asc') -> ToyQuery[*FieldsT,]: ...

    @overload
    def order_by(self: ToyQuery[Field[K1, V1], *RestT], column: K1, direction: OrderDirection='asc') -> ToyQuery[Field[K1, V1], *RestT]: ...

    @overload
    def order_by(self: ToyQuery[Field[K1, V1], Field[K2, V2], *RestT], column: K2, direction: OrderDirection='asc') -> ToyQuery[Field[K1, V1], Field[K2, V2], *RestT]: ...

    @overload
    def order_by(self: ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT], column: K3, direction: OrderDirection='asc') -> ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], *RestT]: ...

    @overload
    def order_by(self: ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT], column: K4, direction: OrderDirection='asc') -> ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], *RestT]: ...

    @overload
    def order_by(self: ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT], column: K5, direction: OrderDirection='asc') -> ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], *RestT]: ...

    @overload
    def order_by(self: ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT], column: K6, direction: OrderDirection='asc') -> ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], *RestT]: ...

    @overload
    def order_by(self: ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT], column: K7, direction: OrderDirection='asc') -> ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], *RestT]: ...

    @overload
    def order_by(self: ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT], column: K8, direction: OrderDirection='asc') -> ToyQuery[Field[K1, V1], Field[K2, V2], Field[K3, V3], Field[K4, V4], Field[K5, V5], Field[K6, V6], Field[K7, V7], Field[K8, V8], *RestT]: ...

class ToyInsert(TypedDict, closed=True):
    id: NotRequired[int]
    pet_id: int
    name: str
    price: float

class ToyUpdate(TypedDict, closed=True, total=False):
    id: int
    pet_id: int
    name: str
    price: float

class _ToyWrite(_Write[_KindT, *FieldsT], Generic[_KindT, *FieldsT]):

    def values(self: _ToyWrite[InsertResult, *FieldsT], values: ToyInsert) -> _ToyWrite[InsertResult, *FieldsT]: ...

    def values_many(self: _ToyWrite[InsertResult, *FieldsT], rows: Iterable[ToyInsert]) -> _ToyWrite[InsertResult, *FieldsT]: ...

    def on_conflict(self: _ToyWrite[InsertResult, *FieldsT], column: Literal['id', 'pet_id', 'name', 'price', 'total'], *, update: Sequence[Literal['id', 'pet_id', 'name', 'price']]=()) -> _ToyWrite[InsertResult, *FieldsT]: ...

    def set(self: _ToyWrite[UpdateResult, *FieldsT], values: ToyUpdate) -> _ToyWrite[UpdateResult, *FieldsT]: ...
    where: _WriteWhere[_KindT, _ToyWrite[_KindT, *FieldsT], ToyColumns, Literal['toy.id', 'id', 'toy.pet_id', 'pet_id'], Literal['toy.name', 'name'], Never, Never, Never, Literal['toy.price', 'price', 'toy.total', 'total']]

    def where_ref(self: _ToyWrite[UpdateResult, *FieldsT] | _ToyWrite[DeleteResult, *FieldsT], left: ToyColumns | OperationExpression, operator: ComparisonOperator, right: ToyColumns | OperationExpression) -> _ToyWrite[_KindT, *FieldsT]: ...

    @overload
    def returning(self, column: Literal['toy.id', 'id'], /) -> _ToyWrite[_KindT, Field[Literal['id'], int], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['toy.pet_id', 'pet_id'], /) -> _ToyWrite[_KindT, Field[Literal['pet_id'], int], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['toy.name', 'name'], /) -> _ToyWrite[_KindT, Field[Literal['name'], str], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['toy.price', 'price'], /) -> _ToyWrite[_KindT, Field[Literal['price'], float], *FieldsT]: ...

    @overload
    def returning(self, column: Literal['toy.total', 'total'], /) -> _ToyWrite[_KindT, Field[Literal['total'], float], *FieldsT]: ...

    @overload
    def returning(self, first: ToyColumns | list[ToyColumns] | tuple[ToyColumns, ...] | OperationExpression, /, *rest: ToyColumns | list[ToyColumns] | tuple[ToyColumns, ...] | OperationExpression) -> _ToyWrite[_KindT, Field[str, object], *FieldsT]: ...

class DatabaseClient(SchemaClient):

    @overload
    def select_from(self, table: Literal['person']) -> PersonQuery[()]: ...

    @overload
    def select_from(self, table: Literal['pet']) -> PetQuery[()]: ...

    @overload
    def select_from(self, table: Literal['toy']) -> ToyQuery[()]: ...

    @overload
    def insert_into(self, table: Literal['person']) -> _PersonWrite[InsertResult]: ...

    @overload
    def insert_into(self, table: Literal['pet']) -> _PetWrite[InsertResult]: ...

    @overload
    def insert_into(self, table: Literal['toy']) -> _ToyWrite[InsertResult]: ...

    @overload
    def update_table(self, table: Literal['person']) -> _PersonWrite[UpdateResult]: ...

    @overload
    def update_table(self, table: Literal['pet']) -> _PetWrite[UpdateResult]: ...

    @overload
    def update_table(self, table: Literal['toy']) -> _ToyWrite[UpdateResult]: ...

    @overload
    def delete_from(self, table: Literal['person']) -> _PersonWrite[DeleteResult]: ...

    @overload
    def delete_from(self, table: Literal['pet']) -> _PetWrite[DeleteResult]: ...

    @overload
    def delete_from(self, table: Literal['toy']) -> _ToyWrite[DeleteResult]: ...

class DatabaseSchema(SchemaDefinition):
    person: PersonTable
    pet: PetTable
    toy: ToyTable

    @classmethod
    def connect(cls, *, dialect: Dialect, plugins: tuple[QueryPlugin, ...]=()) -> DatabaseClient: ...

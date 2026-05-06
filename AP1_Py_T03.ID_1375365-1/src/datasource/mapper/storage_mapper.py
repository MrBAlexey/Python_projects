from uuid import UUID
from domain.model.board import ActiveMatch, MatchField
from datasource.model.storage_model import MatchRecord, FieldRecord

class StorageDomainBridge:
    @staticmethod
    def to_storage_format(match: ActiveMatch) -> MatchRecord:
        return MatchRecord(
            identifier=match.match_id,
            field_data=FieldRecord(cells=match.field.to_matrix())
        )

    @staticmethod
    def from_storage_format(record: MatchRecord) -> ActiveMatch:
        field = MatchField(record.field_data.cells)
        return ActiveMatch(
            match_id=record.identifier,
            field=field
        )

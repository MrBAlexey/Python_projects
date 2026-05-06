from web.model.api_model import ApiMatch, ApiField
from domain.model.board import ActiveMatch, MatchField

class ApiDomainMapper:
    @staticmethod
    def domain_to_api(match: ActiveMatch) -> ApiMatch:
        return ApiMatch(
            match_id=str(match.match_id),
            field=ApiField(cells=match.field.to_matrix()),
            completed=False
        )

    @staticmethod
    def api_to_domain(api_match: ApiMatch) -> ActiveMatch:
        field_copy = [[cell for cell in row] for row in api_match.field.cells]
        field = MatchField(field_copy)
        return ActiveMatch(match_id=api_match.match_id, field=field)

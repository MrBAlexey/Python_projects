class DependencyHub:
    _singleton = None

    @classmethod
    def get_instance(cls):
        if cls._singleton is None:
            cls._singleton = cls()
        return cls._singleton
    
    def __init__(self):
        from domain.service.game_engine import MatchEngine
        from datasource.repository.game_repo import MatchRepository
        from datasource.service.storage_svc import StorageService
        
        self.match_repo = MatchRepository()
        self.storage_service = StorageService(self.match_repo)
        self.match_engine = MatchEngine()



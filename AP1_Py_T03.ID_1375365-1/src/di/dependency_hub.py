class DependencyHub:
    _singleton = None

    @classmethod
    def get_instance(cls):
        if cls._singleton is None:
            cls._singleton = cls()
        return cls._singleton
    
    def __init__(self):
        from domain.service.game_engine import MatchEngine
        from datasource.storage.game_store import MatchStorage
        from datasource.repository.game_repo import MatchRepository
        from datasource.service.storage_svc import StorageService
        
        self.match_storage = MatchStorage()
        self.match_repo = MatchRepository(self.match_storage)
        self.storage_service = StorageService(self.match_repo)
        self.match_engine = MatchEngine()

"""
Database router for Game Platform
Routes game data models to separate database
"""
from django.db import models


# Models that should go to game_data database
GAME_DATA_MODELS = {
    "services.games": ["Game", "GameSession", "GameServer", "GameBuild"],
    "services.assets": ["Asset", "AssetVersion", "AssetBundle"],
    "services.leaderboards": ["Leaderboard", "LeaderboardEntry", "Season"],
    "services.matchmaking": ["Match", "Lobby", "Queue", "PlayerRating"],
    "services.notifications": ["Notification", "NotificationTemplate", "NotificationPreference"],
    "services.analytics": ["Event", "Metric", "Retention", "Funnel"],
}


class GameDataRouter:
    """
    Route game data models to game_data database
    """
    
    def db_for_read(self, model, **hints):
        if self._is_game_data_model(model):
            return "game_data"
        return "default"
    
    def db_for_write(self, model, **hints):
        if self._is_game_data_model(model):
            return "game_data"
        return "default"
    
    def allow_relation(self, obj1, obj2, **hints):
        # Allow relations within game_data
        if self._is_game_data_model(obj1) and self._is_game_data_model(obj2):
            return True
        # Allow relations within default
        if not self._is_game_data_model(obj1) and not self._is_game_data_model(obj2):
            return True
        # Deny cross-database relations
        return False
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if db == "game_data":
            return app_label in GAME_DATA_MODELS
        elif db == "default":
            return app_label not in GAME_DATA_MODELS
        return None
    
    def _is_game_data_model(self, model_or_obj):
        """Check if model belongs to game data database"""
        if hasattr(model_or_obj, "_meta"):
            model = model_or_obj
        else:
            model = model_or_obj.__class__
        
        app_label = model._meta.app_label
        model_name = model.__name__
        
        if app_label in GAME_DATA_MODELS:
            return model_name in GAME_DATA_MODELS[app_label]
        
        return False

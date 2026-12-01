"""
Matchmaking WebSocket consumer
"""
import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

logger = logging.getLogger("services.matchmaking")


class MatchmakingConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for matchmaking"""
    
    async def connect(self):
        self.user = self.scope["user"]
        
        if self.user.is_anonymous:
            await self.close(code=4001)
            return
        
        self.user_group_name = f"user_{self.user.id}"
        self.queue_group_name = "matchmaking_queue"
        
        # Join user group
        await self.channel_layer.group_add(self.user_group_name, self.channel_name)
        await self.channel_layer.group_add(self.queue_group_name, self.channel_name)
        
        await self.accept()
        
        # Send current queue status
        await self.send(text_data=json.dumps({
            "type": "queue_status",
            "position": await self._get_queue_position(),
            "estimated_wait": await self._get_estimated_wait(),
        }))
    
    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.user_group_name, self.channel_name)
        await self.channel_layer.group_discard(self.queue_group_name, self.channel_name)
        
        # Remove from queue if in queue
        await self._leave_queue()
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get("type")
        
        if message_type == "join_queue":
            await self._join_queue(data.get("game_mode"), data.get("platform"))
        elif message_type == "leave_queue":
            await self._leave_queue()
        elif message_type == "accept_match":
            await self._accept_match(data.get("match_id"))
        elif message_type == "decline_match":
            await self._decline_match(data.get("match_id"))
    
    # Queue management
    async def _join_queue(self, game_mode: str, platform: str = None):
        # Add to matchmaking queue
        await self.send(text_data=json.dumps({
            "type": "queue_joined",
            "game_mode": game_mode,
            "platform": platform,
        }))
    
    async def _leave_queue(self):
        await self.send(text_data=json.dumps({"type": "queue_left"}))
    
    async def _accept_match(self, match_id: str):
        # Notify match service
        await self.channel_layer.group_send(
            f"match_{match_id}",
            {"type": "player_accepted", "player_id": str(self.user.id)}
        )
    
    async def _decline_match(self, match_id: str):
        await self.channel_layer.group_send(
            f"match_{match_id}",
            {"type": "player_declined", "player_id": str(self.user.id)}
        )
    
    @database_sync_to_async
    def _get_queue_position(self):
        return 0
    
    @database_sync_to_async
    def _get_estimated_wait(self):
        return 30
    
    # Handlers
    async def queue_update(self, event):
        await self.send(text_data=json.dumps(event))
    
    async def match_found(self, event):
        await self.send(text_data=json.dumps({
            "type": "match_found",
            "match_id": event["match_id"],
            "game_mode": event["game_mode"],
            "players": event["players"],
            "server": event.get("server"),
        }))
    
    async def match_cancelled(self, event):
        await self.send(text_data=json.dumps({"type": "match_cancelled"}))

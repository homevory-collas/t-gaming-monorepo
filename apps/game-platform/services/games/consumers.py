"""
WebSocket consumers for real-time game features
"""
import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model

User = get_user_model()
logger = logging.getLogger("services.games")


class GameConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for game sessions"""
    
    async def connect(self):
        self.game_id = self.scope["url_route"]["kwargs"]["game_id"]
        self.user = self.scope["user"]
        
        if self.user.is_anonymous:
            await self.close(code=4001)
            return
        
        # Check if user can access this game
        can_access = await self._check_game_access()
        if not can_access:
            await self.close(code=4003)
            return
        
        self.room_group_name = f"game_{self.game_id}"
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Notify others
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "player_joined",
                "player_id": str(self.user.id),
                "username": self.user.username,
            }
        )
    
    async def disconnect(self, close_code):
        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
            
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "player_left",
                    "player_id": str(self.user.id),
                }
            )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get("type")
        
        if message_type == "game_action":
            # Broadcast game action to other players
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "game_action",
                    "player_id": str(self.user.id),
                    "action": data.get("action"),
                    "payload": data.get("payload"),
                }
            )
        elif message_type == "chat":
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_message",
                    "player_id": str(self.user.id),
                    "username": self.user.username,
                    "message": data.get("message"),
                }
            )
    
    # Handlers for group messages
    async def player_joined(self, event):
        await self.send(text_data=json.dumps(event))
    
    async def player_left(self, event):
        await self.send(text_data=json.dumps(event))
    
    async def game_action(self, event):
        await self.send(text_data=json.dumps(event))
    
    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event))
    
    @database_sync_to_async
    def _check_game_access(self):
        # Implement game access check
        return True

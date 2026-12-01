"""
Notifications WebSocket consumer
"""
import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async

logger = logging.getLogger("services.notifications")


class NotificationConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time notifications"""
    
    async def connect(self):
        self.user = self.scope["user"]
        
        if self.user.is_anonymous:
            await self.close(code=4001)
            return
        
        self.user_group_name = f"notifications_{self.user.id}"
        
        await self.channel_layer.group_add(self.user_group_name, self.channel_name)
        await self.accept()
        
        # Send unread count
        unread_count = await self._get_unread_count()
        await self.send(text_data=json.dumps({
            "type": "unread_count",
            "count": unread_count,
        }))
    
    async def disconnect(self, close_code):
        if hasattr(self, "user_group_name"):
            await self.channel_layer.group_discard(self.user_group_name, self.channel_name)
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get("type")
        
        if message_type == "mark_read":
            await self._mark_read(data.get("notification_ids"))
        elif message_type == "mark_all_read":
            await self._mark_all_read()
        elif message_type == "get_unread":
            unread_count = await self._get_unread_count()
            await self.send(text_data=json.dumps({
                "type": "unread_count",
                "count": unread_count,
            }))
    
    @database_sync_to_async
    def _get_unread_count(self):
        from services.notifications.models import Notification
        return Notification.objects.filter(user=self.user, is_read=False).count()
    
    @database_sync_to_async
    def _mark_read(self, notification_ids):
        from services.notifications.models import Notification
        Notification.objects.filter(id__in=notification_ids, user=self.user).update(is_read=True)
    
    @database_sync_to_async
    def _mark_all_read(self):
        from services.notifications.models import Notification
        Notification.objects.filter(user=self.user, is_read=False).update(is_read=True)
    
    # Handler for group messages
    async def notification_new(self, event):
        await self.send(text_data=json.dumps({
            "type": "notification_new",
            "notification": event["notification"],
        }))
    
    async def unread_count_update(self, event):
        await self.send(text_data=json.dumps({
            "type": "unread_count",
            "count": event["count"],
        }))

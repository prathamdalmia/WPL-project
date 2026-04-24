from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    pic = models.URLField(max_length=500, default="https://img.freepik.com/premium-vector/anonymous-user-flat-icon-vector-illustration-with-long-shadow_520826-1932.jpg")

    def __str__(self):
        return self.username

class Chat(models.Model):
    chat_name = models.CharField(max_length=255, blank=True, null=True)
    is_group_chat = models.BooleanField(default=False)
    users = models.ManyToManyField(User, related_name="chats")
    latest_message = models.ForeignKey('Message', on_delete=models.SET_NULL, null=True, blank=True, related_name="+")
    group_admin = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="admin_chats")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.chat_name if self.chat_name else f"Chat {self.id}"

class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="messages")
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name="messages_set")
    content = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Message {self.id} by {self.sender.username}"

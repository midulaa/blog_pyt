from django.db import models
from mongoengine import Document, StringField, DateTimeField, FileField
from datetime import datetime
from django.contrib.auth.models import User

class BlogPost(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField()
    author = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)
    image = models.CharField(max_length=255, blank=True, null=True)  # already present
    category = models.CharField(max_length=50, choices=[
        ('Education', 'Education'),
        ('Travel', 'Travel'),
        ('Personal', 'Personal'),
        ('Books', 'Books'),
    ])
    likes = models.ManyToManyField(User, related_name='liked_posts', blank=True)

    def total_likes(self):
        return self.likes.count()

class Comment(models.Model):
    post = models.ForeignKey(BlogPost, related_name='comments', on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

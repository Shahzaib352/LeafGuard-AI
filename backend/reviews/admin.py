from django.contrib import admin

from .models import Notification, ReviewCase

admin.site.register(ReviewCase)
admin.site.register(Notification)

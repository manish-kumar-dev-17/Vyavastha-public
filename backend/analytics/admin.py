from django.contrib import admin
from .models import ModelVersion


@admin.register(ModelVersion)
class ModelVersionAdmin(admin.ModelAdmin):
    list_display = ('model_name', 'version_tag', 'model_type', 'accuracy', 'f1_score', 'is_active', 'trained_at')
    list_filter = ('model_type', 'is_active')
    search_fields = ('model_name', 'version_tag')

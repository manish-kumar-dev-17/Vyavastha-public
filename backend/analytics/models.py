from django.db import models


class ModelVersion(models.Model):
    """
    ML/AI model registry tracking trained weights, metrics, and active deployment status.
    """
    TYPE_CLASSIFICATION = 'CLASSIFICATION'
    TYPE_SEVERITY = 'SEVERITY'
    TYPE_DUPLICATE = 'DUPLICATE'
    TYPE_VERIFICATION = 'VERIFICATION'

    MODEL_TYPE_CHOICES = [
        (TYPE_CLASSIFICATION, 'Visual Category Classifier (MobileNetV2)'),
        (TYPE_SEVERITY, 'Severity & Priority Estimator'),
        (TYPE_DUPLICATE, 'Image Embeddings Duplicate Detector'),
        (TYPE_VERIFICATION, 'Repair Verification Assistant'),
    ]

    model_name = models.CharField(max_length=120)
    version_tag = models.CharField(max_length=40, unique=True)
    model_type = models.CharField(max_length=30, choices=MODEL_TYPE_CHOICES, default=TYPE_CLASSIFICATION)
    weights_path = models.CharField(max_length=255, help_text="Path to saved model weights or artifact file.")
    accuracy = models.FloatField(default=0.0)
    precision = models.FloatField(default=0.0)
    recall = models.FloatField(default=0.0)
    f1_score = models.FloatField(default=0.0)
    is_active = models.BooleanField(default=True)
    trained_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-trained_at']

    def __str__(self):
        return f"{self.model_name} [{self.version_tag}] - Active: {self.is_active}"

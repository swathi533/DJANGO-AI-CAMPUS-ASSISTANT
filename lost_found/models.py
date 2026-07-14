from django.db import models
from django.conf import settings

CATEGORY_CHOICES = (
    ('electronics', 'Electronics'),
    ('books', 'Books & Notebooks'),
    ('clothing', 'Clothing'),
    ('accessories', 'Accessories (bags, watches, etc.)'),
    ('documents', 'Documents (ID Cards, Hall tickets, etc.)'),
    ('keys', 'Keys'),
    ('other', 'Other'),
)

class LostItem(models.Model):
    STATUS_CHOICES = (
        ('lost', 'Lost'),
        ('found', 'Found/Resolved'),
        ('claimed', 'Claimed'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    location = models.CharField(max_length=200, help_text="Where did you lose the item?")
    date_lost = models.DateField()
    image = models.ImageField(upload_to='lost_items/', blank=True, null=True)
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lost_items')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='lost')
    contact_info = models.CharField(max_length=100, help_text="Your phone number or email")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

class FoundItem(models.Model):
    STATUS_CHOICES = (
        ('unclaimed', 'Unclaimed'),
        ('claimed', 'Claimed/Resolved'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    location = models.CharField(max_length=200, help_text="Where did you find the item?")
    date_found = models.DateField()
    image = models.ImageField(upload_to='found_items/', blank=True, null=True)
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='found_items')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='unclaimed')
    contact_info = models.CharField(max_length=100, help_text="Where is the item kept, or how to contact you?")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

from django.db import models
from django.contrib.auth.models import User

class MasterAppliance(models.Model):
    category_name = models.CharField(max_length=100, unique=True)
    min_watts = models.IntegerField()
    max_watts = models.IntegerField()

    def __str__(self):
        return f"{self.category_name} ({self.min_watts}W - {self.max_watts}W)"

class UserAppliance(models.Model):
    CATEGORY_CHOICES = [
        ('Fan', 'Fan'),
        ('AC', 'AC'),
        ('TV', 'TV'),
        ('Fridge', 'Fridge'),
        ('Cooler', 'Cooler'),
        ('Water Motor', 'Water Motor'),
        ('Other', 'Other'),
    ]

    FREQUENCY_CHOICES = [
        ('Rarely', 'Rarely-1hr'),
        ('Sometimes', 'Sometimes-3hr'),
        ('Frequently', 'Frequently-6hr'),
        ('Most Frequently', 'Most Frequently - More than 12hrs'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appliances')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    custom_name = models.CharField(max_length=100, blank=True, null=True, help_text="Used if 'Other' is selected")
    watts = models.IntegerField()
    usage_frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)

    @property
    def hours_per_day(self):
        mapping = {
            'Rarely': 1,
            'Sometimes': 3,
            'Frequently': 6,
            'Most Frequently': 12,
        }
        return mapping.get(self.usage_frequency, 0)

    @property
    def daily_kwh(self):
        return (self.watts * self.hours_per_day) / 1000

    @property
    def monthly_kwh(self):
        return self.daily_kwh * 30

    def __str__(self):
        name = self.custom_name if self.category == 'Other' and self.custom_name else self.category
        return f"{name} - {self.user.username}"

class MonthlyBill(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bills')
    month = models.IntegerField()
    year = models.IntegerField()
    total_units = models.FloatField()
    calculated_cost = models.FloatField()

    class Meta:
        unique_together = ('user', 'month', 'year')

    def __str__(self):
        return f"{self.user.username} - {self.month}/{self.year} ({self.total_units} units)"

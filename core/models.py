from django.db import models
from django.utils import timezone

STATUS_CHOICES = [
    ('planning', 'Planning'),
    ('active', 'Active'),
    ('completed', 'Completed'),
    ('on-hold', 'On Hold'),
]

class CompanySetting(models.Model):
    name = models.CharField(max_length=200, default='PROJECTTEAM')
    logo = models.ImageField(upload_to='logos/', null=True, blank=True)
    background_media = models.FileField(upload_to='backgrounds/', null=True, blank=True)
    hero_heading = models.CharField(max_length=255, default='Built for the biggest projects.')
    hero_subtext = models.TextField(default='ProjectTeam.com is an all in one construction management platform that is fast, easy-to-use and customizable to fit your exact business needs.')

    def __str__(self):
        return self.name

class Project(models.Model):
    name = models.CharField(max_length=255)
    client = models.CharField(max_length=255, blank=True)
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='planning')

    def __str__(self):
        return self.name

class Notification(models.Model):
    title = models.CharField(max_length=255)
    message = models.TextField(blank=True)
    image = models.ImageField(upload_to='notifications/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class ReportRequest(models.Model):
    requested_by = models.CharField(max_length=255, blank=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    generated_file = models.FileField(upload_to='reports/', null=True, blank=True)

    def __str__(self):
        return f"{self.title} - {self.requested_by or 'anonymous'}"


# ------------------- SITE REPORT -------------------

class SiteReport(models.Model):
    date = models.DateField()
    compiled_by = models.CharField(max_length=255)
    project_title = models.CharField(max_length=255)
    project_location = models.CharField(max_length=255)
    weather_conditions = models.CharField(max_length=100, choices=[
        ("Windy", "Windy"),
        ("Overcast", "Overcast"),
        ("Sunny", "Sunny"),
        ("Cloudy", "Cloudy"),
        ("Rain", "Rain"),
        ("Other", "Other"),
    ])
    temperature = models.CharField(max_length=50, blank=True, null=True)
    recommendations = models.TextField(blank=True, null=True)
    safety_notes = models.TextField(blank=True, null=True)

    # ✅ New field for another company's logo
    partner_logo = models.ImageField(upload_to="partner_logos/", null=True, blank=True)

    def __str__(self):
        return f"{self.project_title} - {self.date}"

class SiteReportAttachment(models.Model):
    report = models.ForeignKey(SiteReport, related_name="attachments", on_delete=models.CASCADE)
    file = models.FileField(upload_to="site_reports/")

    def __str__(self):
        return f"Attachment for {self.report.project_title}"

class LabourTracking(models.Model):
    report = models.ForeignKey(SiteReport, related_name="labours", on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    position = models.CharField(max_length=255)
    description = models.TextField()
    is_skilled = models.BooleanField(default=True)

class EquipmentTracking(models.Model):
    report = models.ForeignKey(SiteReport, related_name="equipments", on_delete=models.CASCADE)
    equipment_type = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()
    assignment = models.CharField(max_length=255)
    hours_worked = models.DecimalField(max_digits=5, decimal_places=2)

class MaterialQuantity(models.Model):
    report = models.ForeignKey(SiteReport, related_name="materials", on_delete=models.CASCADE)
    material_type = models.CharField(max_length=255)
    zone = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()
    order_no = models.CharField(max_length=100)

class WorkOnSite(models.Model):
    report = models.ForeignKey(SiteReport, related_name="works", on_delete=models.CASCADE)
    work_definition = models.CharField(max_length=255)
    zone = models.CharField(max_length=255)
    status = models.CharField(max_length=100)
    completion_percent = models.PositiveIntegerField()

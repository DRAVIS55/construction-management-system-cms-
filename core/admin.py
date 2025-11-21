
from django.contrib import admin
from .models import CompanySetting, Project, Notification, ReportRequest

@admin.register(CompanySetting)
class CompanySettingAdmin(admin.ModelAdmin):
    list_display = ('name', 'hero_heading')

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'client', 'status', 'start_date', 'end_date')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at')

@admin.register(ReportRequest)
class ReportRequestAdmin(admin.ModelAdmin):
    list_display = ('title', 'requested_by', 'created_at')
from django.contrib import admin
from .models import SiteReport, LabourTracking, EquipmentTracking, MaterialQuantity, WorkOnSite

class LabourInline(admin.TabularInline):
    model = LabourTracking
    extra = 1

class EquipmentInline(admin.TabularInline):
    model = EquipmentTracking
    extra = 1

class MaterialInline(admin.TabularInline):
    model = MaterialQuantity
    extra = 1

class WorkInline(admin.TabularInline):
    model = WorkOnSite
    extra = 1

@admin.register(SiteReport)
class SiteReportAdmin(admin.ModelAdmin):
    list_display = ("project_title", "date", "compiled_by", "project_location", "weather_conditions")
    inlines = [LabourInline, EquipmentInline, MaterialInline, WorkInline]
    search_fields = ("project_title", "compiled_by", "project_location")
    list_filter = ("weather_conditions", "date")

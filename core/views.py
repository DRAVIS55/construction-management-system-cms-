
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from .models import CompanySetting, Project, Notification, ReportRequest
from .forms import ReportFilterForm
import csv
from django.utils import timezone

def get_company():
    s = CompanySetting.objects.first()
    if not s:
        s = CompanySetting.objects.create()
    return s

def dashboard(request):
    company = get_company()
    features = [
        {'title':'Easy to use', 'desc':'Intuitive UX to get teams productive quickly.'},
        {'title':'Robust features', 'desc':'Scheduling, budget tracking, document control.'},
        {'title':'FedRamp-Authorized', 'desc':'Enterprise-grade security and compliance.'},
    ]
    notifications = Notification.objects.order_by('-created_at')[:6]
    return render(request, 'core/dashboard.html', {
        'company': company, 'features': features, 'notifications': notifications
    })

def request_demo(request):
    if request.method == 'POST':
        name = request.POST.get('name') or 'anonymous'
        message = request.POST.get('message','')
        # For demo purposes we create a ReportRequest entry as a lightweight lead
        r = ReportRequest.objects.create(requested_by=name, title='Demo Request', description=message)
        return render(request, 'core/demo_thanks.html', {'name': name})
    return render(request, 'core/request_demo.html')

def generate_report_csv(request):
    form = ReportFilterForm(request.GET or None)
    qs = Project.objects.all().order_by('start_date')
    if form.is_valid():
        start = form.cleaned_data.get('start_date')
        end = form.cleaned_data.get('end_date')
        status = form.cleaned_data.get('status') or None
        if start:
            qs = qs.filter(start_date__gte=start)
        if end:
            qs = qs.filter(end_date__lte=end)
        if status:
            qs = qs.filter(status=status)
    # return CSV file
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="projects_report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Name','Client','Budget','Start Date','End Date','Status'])
    for p in qs:
        writer.writerow([p.name, p.client, f"{p.budget}", p.start_date, p.end_date or '', p.status])
    return response

def notifications_api(request):
    notes = Notification.objects.order_by('-created_at')[:8]
    data = []
    for n in notes:
        data.append({'title':n.title, 'message':n.message, 'image': n.image.url if n.image else None, 'created_at': n.created_at.isoformat()})
    return JsonResponse({'notifications': data})

from django.contrib.auth.views import LoginView

class CustomLoginView(LoginView):
    template_name = "core/login.html"



from django.shortcuts import redirect
from django.contrib.auth import logout

def logout_view(request):
    """Logs out the current user and redirects to home page"""
    logout(request)
    return redirect("/")   # Redirects to homepage
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import (
    CompanySetting, Project, Notification, ReportRequest, 
    SiteReport, LabourTracking, EquipmentTracking, 
    MaterialQuantity, WorkOnSite
)

def admin_dashboard(request):
    if request.method == "POST":
        action = request.POST.get("action")

        # ----------------- COMPANY SETTINGS -----------------
        if action == "update_company":
            company = CompanySetting.objects.first() or CompanySetting()
            company.name = request.POST.get("name")
            company.hero_heading = request.POST.get("hero_heading")
            company.hero_subtext = request.POST.get("hero_subtext")
            if request.FILES.get("logo"):
                company.logo = request.FILES.get("logo")
            if request.FILES.get("background_media"):
                company.background_media = request.FILES.get("background_media")
            company.save()
            messages.success(request, "🏢 Company settings updated!")

        # ----------------- PROJECT -----------------
        elif action == "add_project":
            Project.objects.create(
                name=request.POST.get("name"),
                client=request.POST.get("client"),
                budget=request.POST.get("budget") or 0,
                status=request.POST.get("status") or "planning"
            )
            messages.success(request, "✅ Project added!")

        elif action == "delete_project":
            get_object_or_404(Project, id=request.POST.get("id")).delete()
            messages.success(request, "🗑️ Project deleted!")

        # ----------------- NOTIFICATION -----------------
        elif action == "add_notification":
            Notification.objects.create(
                title=request.POST.get("title"),
                message=request.POST.get("message"),
                image=request.FILES.get("image")
            )
            messages.success(request, "🔔 Notification added!")

        elif action == "delete_notification":
            get_object_or_404(Notification, id=request.POST.get("id")).delete()
            messages.success(request, "🗑️ Notification deleted!")

        # ----------------- REPORT REQUEST -----------------
        elif action == "add_report_request":
            ReportRequest.objects.create(
                requested_by=request.POST.get("requested_by"),
                title=request.POST.get("title"),
                description=request.POST.get("description"),
                generated_file=request.FILES.get("generated_file")
            )
            messages.success(request, "📄 Report request added!")

        elif action == "delete_report_request":
            get_object_or_404(ReportRequest, id=request.POST.get("id")).delete()
            messages.success(request, "🗑️ Report request deleted!")

        # ----------------- SITE REPORT -----------------
        elif action == "delete_site_report":
            get_object_or_404(SiteReport, id=request.POST.get("id")).delete()
            messages.success(request, "🗑️ Site report deleted!")

        return redirect("core:admin_dashboard")

    # GET request
    context = {
        "company": CompanySetting.objects.first(),
        "projects": Project.objects.all(),
        "notifications": Notification.objects.all(),
        "report_requests": ReportRequest.objects.all(),
        "site_reports": SiteReport.objects.all(),
        "status_choices": Project._meta.get_field("status").choices,
    }
    return render(request, "core/admin_dashboard.html", context)

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .models import (
    SiteReport,
    LabourTracking,
    EquipmentTracking,
    MaterialQuantity,
    WorkOnSite,
    SiteReportAttachment,
    CompanySetting,
)
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import os

@login_required
def submit_site_report(request):
    conditions = ["Windy", "Overcast", "Sunny", "Cloudy", "Rain", "Other"]
    company = CompanySetting.objects.first()

    if request.method == "POST":
        report = SiteReport.objects.create(
            date=request.POST.get("date"),
            compiled_by=request.POST.get("compiled_by"),
            project_title=request.POST.get("project_title"),
            project_location=request.POST.get("project_location"),
            weather_conditions=request.POST.get("weather_conditions"),
            temperature=request.POST.get("temperature"),
            safety_notes=request.POST.get("safety_notes"),
            recommendations=request.POST.get("recommendations"),
            partner_logo=request.FILES.get("partner_logo"),  # ✅ Added
        )

        # --- Multiple attachments ---
        for file in request.FILES.getlist("attachments"):
            SiteReportAttachment.objects.create(report=report, file=file)

        # Skilled labour
        for name, pos, desc in zip(
            request.POST.getlist("skilled_name[]"),
            request.POST.getlist("skilled_position[]"),
            request.POST.getlist("skilled_desc[]"),
        ):
            if name.strip():
                LabourTracking.objects.create(
                    report=report, name=name, position=pos, description=desc, is_skilled=True
                )

        # Unskilled labour
        for name, pos, desc in zip(
            request.POST.getlist("unskilled_name[]"),
            request.POST.getlist("unskilled_position[]"),
            request.POST.getlist("unskilled_desc[]"),
        ):
            if name.strip():
                LabourTracking.objects.create(
                    report=report, name=name, position=pos, description=desc, is_skilled=False
                )

        # Equipment
        for etype, qty, assignment, hrs in zip(
            request.POST.getlist("equip_type[]"),
            request.POST.getlist("equip_qty[]"),
            request.POST.getlist("equip_assignment[]"),
            request.POST.getlist("equip_hours[]"),
        ):
            if etype.strip():
                EquipmentTracking.objects.create(
                    report=report,
                    equipment_type=etype,
                    quantity=int(qty or 0),
                    assignment=assignment,
                    hours_worked=float(hrs or 0),
                )

        # Works
        for wdef, zone, status, percent in zip(
            request.POST.getlist("work_def[]"),
            request.POST.getlist("work_zone[]"),
            request.POST.getlist("work_status[]"),
            request.POST.getlist("work_percent[]"),
        ):
            if wdef.strip():
                WorkOnSite.objects.create(
                    report=report,
                    work_definition=wdef,
                    zone=zone,
                    status=status,
                    completion_percent=int(percent or 0),
                )

        # Materials
        for mtype, zone, qty, order in zip(
            request.POST.getlist("mat_type[]"),
            request.POST.getlist("mat_zone[]"),
            request.POST.getlist("mat_qty[]"),
            request.POST.getlist("mat_order[]"),
        ):
            if mtype.strip():
                MaterialQuantity.objects.create(
                    report=report,
                    material_type=mtype,
                    zone=zone,
                    quantity=int(qty or 0),
                    order_no=order,
                )

        return redirect("core:download_report", report_id=report.id)

    return render(request, "core/site_report_form.html", {"conditions": conditions, "company": company})


from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
import os
from .models import SiteReport, CompanySetting


def download_report_pdf(request, report_id):
    report = get_object_or_404(SiteReport, pk=report_id)
    company = CompanySetting.objects.first()

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="SiteReport_{report.id}.pdf"'

    # PDF setup
    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        leftMargin=50,
        rightMargin=50,
        topMargin=50,
        bottomMargin=50,
    )

    styles = getSampleStyleSheet()
    normal = ParagraphStyle(
        "normal", parent=styles["Normal"], fontName="Helvetica", fontSize=11, leading=15, textColor=colors.black
    )
    bold = ParagraphStyle(
        "bold", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=colors.black
    )
    title = ParagraphStyle(
        "title",
        parent=styles["Title"],
        alignment=1,
        fontName="Helvetica-Bold",
        fontSize=18,
        textColor=colors.HexColor("#1F3C88"),
    )
    section_header = ParagraphStyle(
        "section_header",
        parent=bold,
        fontSize=12,
        spaceAfter=6,
        textColor=colors.HexColor("#1F3C88"),
    )

    elements = []

    # ---------------- LOGOS AND TITLE ----------------
    logo_row = []
    partner_logo = None
    company_logo = None

    if report.partner_logo and hasattr(report.partner_logo, "path"):
        try:
            if os.path.exists(report.partner_logo.path):
                partner_logo = report.partner_logo.path
        except:
            partner_logo = None

    if company and company.logo and hasattr(company.logo, "path"):
        try:
            if os.path.exists(company.logo.path):
                company_logo = company.logo.path
        except:
            company_logo = None

    if partner_logo:
        logo_row.append(Image(partner_logo, width=80, height=60))
    else:
        logo_row.append(Paragraph("<b>Partner Company</b>", normal))

    logo_row.append(Paragraph("<b>SITE REPORT</b>", title))

    if company_logo:
        logo_row.append(Image(company_logo, width=80, height=60))
    else:
        logo_row.append(Paragraph(company.name if company else "Company", normal))

    logo_table = Table([logo_row], colWidths=[100, 300, 100])
    logo_table.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(logo_table)
    elements.append(Spacer(1, 20))

    # ---------------- GENERAL INFORMATION ----------------
    elements.append(Paragraph("<b>GENERAL INFORMATION</b>", section_header))
    general_info_data = [
        ["Date:", str(report.date or ""), "Compiled By:", report.compiled_by or ""],
        ["Project Title:", report.project_title or "", "Project Location:", report.project_location or ""],
    ]
    general_info_table = Table(general_info_data, colWidths=[100, 170, 100, 170])
    general_info_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("FONTSIZE", (0, 0), (-1, -1), 10.5),
    ]))
    elements.append(general_info_table)
    elements.append(Spacer(1, 18))

    # ---------------- WEATHER CONDITIONS ----------------
    elements.append(Paragraph("<b>WEATHER CONDITIONS</b>", section_header))
    weather_data = [["WINDY", "OVERCAST", "SUNNY", "CLOUDY", "RAIN", "OTHER"]]
    weather_table = Table(weather_data, colWidths=[60, 80, 60, 70, 60, 70])
    weather_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
    ]))
    elements.append(weather_table)
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(f"Weather Selected: <b>{report.weather_conditions or 'N/A'}</b>", normal))
    elements.append(Paragraph(f"Temperature: <b>{report.temperature or 'N/A'}</b>", normal))
    elements.append(Spacer(1, 20))

    # ---------------- TABLE HELPER ----------------
    def add_table(title, headers, rows):
        if not rows:
            return
        elements.append(Paragraph(title, section_header))
        table = Table([headers] + rows, repeatRows=1, colWidths="*")
        table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
            ("ALIGN", (0, 0), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
            ("FONTSIZE", (0, 0), (-1, -1), 10.5),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 12))

    # ---------------- LABOUR TRACKING ----------------
    skilled = report.labours.filter(is_skilled=True)
    unskilled = report.labours.filter(is_skilled=False)

    if skilled.exists():
        skilled_rows = [[l.name, l.position, l.description] for l in skilled]
        add_table("Skilled Labour", ["Name", "Position", "Description"], skilled_rows)

    if unskilled.exists():
        unskilled_rows = [[l.name, l.position, l.description] for l in unskilled]
        add_table("Unskilled Labour", ["Name", "Position", "Description"], unskilled_rows)

    # ---------------- EQUIPMENT TRACKING ----------------
    if report.equipments.exists():
        eq_rows = [
            [e.equipment_type, e.quantity, e.assignment, e.hours_worked]
            for e in report.equipments.all()
        ]
        add_table("Equipment Tracking", ["Type", "Quantity", "Assignment", "Hours Worked"], eq_rows)

    # ---------------- WORKS ON SITE ----------------
    if report.works.exists():
        w_rows = [
            [w.work_definition, w.zone, w.status, f"{w.completion_percent}%"]
            for w in report.works.all()
        ]
        add_table("Works on Site", ["Work Definition", "Zone", "Status", "Completion %"], w_rows)

    # ---------------- MATERIAL QUANTITIES ----------------
    if report.materials.exists():
        m_rows = [
            [m.material_type, m.zone, m.quantity, m.order_no]
            for m in report.materials.all()
        ]
        add_table("Material Quantities", ["Type", "Zone", "Quantity", "Order No"], m_rows)

    # ---------------- SAFETY ----------------
    elements.append(Paragraph("SAFETY", section_header))
    safety_text = report.safety_notes or "No safety notes recorded."
    elements.append(Paragraph(f"{safety_text} " + "." * (120 - len(safety_text)), normal))
    elements.append(Spacer(1, 12))

    # ---------------- RECOMMENDATIONS / COMMENTS ----------------
    elements.append(Paragraph("RECOMMENDATION / COMMENTS", section_header))
    rec_text = report.recommendations or "No recommendations or comments available."
    elements.append(Paragraph(f"{rec_text} " + "." * (120 - len(rec_text)), normal))
    elements.append(Spacer(1, 18))

    # ---------------- ATTACHMENTS ----------------
    if report.attachments.exists():
        elements.append(Paragraph("ATTACHMENTS", section_header))
        for attach in report.attachments.all():
            file_path = attach.file.path
            if os.path.exists(file_path):
                if file_path.lower().endswith((".png", ".jpg", ".jpeg")):
                    elements.append(Image(file_path, width=250, height=180))
                else:
                    elements.append(Paragraph(f"📎 {os.path.basename(file_path)}", normal))
                elements.append(Spacer(1, 6))

    # ---------------- CERTIFICATION ----------------
    elements.append(Spacer(1, 20))
    elements.append(Paragraph("CERTIFICATION", section_header))
    elements.append(
        Paragraph(
            f"I, {report.compiled_by}, certify that I have compiled this site report and that the information contained herein is accurate and up to date.",
            normal,
        )
    )
    elements.append(Spacer(1, 25))
    elements.append(Paragraph("Signature: ....................................................", normal))
    elements.append(Paragraph(f"Date: {report.date}", normal))

    doc.build(elements)
    return response


from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from .models import SiteReport


def manager_dashboard(request):
    """Main dashboard page"""
    return render(request, "core/manager_dashboard.html")


def manager_reports_api(request):
    """Return all reports list"""
    reports = SiteReport.objects.all().order_by("-date").values(
        "id", "date", "project_title", "project_location", "compiled_by", "weather_conditions"
    )
    return JsonResponse(list(reports), safe=False)

@login_required
def manager_report_detail_api(request, report_id):
    """Return one report with all related data"""
    report = get_object_or_404(SiteReport, id=report_id)
    data = {
        "id": report.id,
        "date": str(report.date),
        "compiled_by": report.compiled_by,
        "project_title": report.project_title,
        "project_location": report.project_location,
        "weather_conditions": report.weather_conditions,
        "temperature": report.temperature,
        "safety_notes": report.safety_notes,
        "recommendations": report.recommendations,
        "attachments": [
            {"name": att.file.name.split("/")[-1], "url": att.file.url}
            for att in report.attachments.all()
        ],
        "labours": [
            {"name": l.name, "position": l.position, "desc": l.description, "is_skilled": l.is_skilled}
            for l in report.labours.all()
        ],
        "equipments": [
            {"type": e.equipment_type, "qty": e.quantity, "assignment": e.assignment, "hours": float(e.hours_worked)}
            for e in report.equipments.all()
        ],
        "materials": [
            {"type": m.material_type, "zone": m.zone, "qty": m.quantity, "order": m.order_no}
            for m in report.materials.all()
        ],
        "works": [
            {"def": w.work_definition, "zone": w.zone, "status": w.status, "percent": w.completion_percent}
            for w in report.works.all()
        ],
    }
    return JsonResponse(data)


def manager_report_download(request, report_id):
    """Download the associated PDF"""
    return download_report_pdf(request, report_id)

@csrf_exempt
def manager_report_delete(request, report_id):
    """Delete a report"""
    if request.method != "POST":
        return HttpResponseForbidden("Invalid request method.")
    report = get_object_or_404(SiteReport, id=report_id)
    report.delete()
    return JsonResponse({"success": True})

from django.shortcuts import render, redirect
from django.contrib import messages
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime, timedelta
import time
from googleapiclient.errors import HttpError
from django.http import JsonResponse
from .models import TrailerSelection, WorkDay
from django.contrib.messages import get_messages
from django.http import JsonResponse
from django.conf import settings
from pathlib import Path
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib import messages


# =========================================================
# GOOGLE SHEETS SETUP
# =========================================================

SCOPE = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive"
]

SPREADSHEET_ID = "1MrGvUcus3F8fyGlqVvWYB-udybH0qNlq5JLQY2g_gMs"

creds = Credentials.from_service_account_file(
    Path(settings.BASE_DIR) / "credentials.json",
    scopes=SCOPE
)

client = gspread.authorize(creds)
sheet = client.open_by_key(SPREADSHEET_ID).sheet1


def views_sheetprint(request):

    print("VIEW HIT")

    # =========================================================
    # GET SAVED TRAILER COUNTS FROM DATABASE
    # =========================================================

    trailer_counts = {}

    workdays = WorkDay.objects.all()

    for workday in workdays:

        day_name = workday.get_day_display()

        try:
            trailer_selection = TrailerSelection.objects.get(day=workday)

            trailer_counts[day_name] = trailer_selection.trailers_count

        except TrailerSelection.DoesNotExist:

            trailer_counts[day_name] = 0

    # =========================================================
    # FIND THE DATE TO SHOW IN THE DATE PICKER
    # =========================================================

    last_used_date_str = request.session.get("last_start_date")

    if last_used_date_str:

        last_used_date = datetime.strptime(
            last_used_date_str,
            "%Y-%m-%d"
        )

        next_monday = last_used_date + timedelta(days=7)

    else:

        today = datetime.today()

        days_until_monday = (7 - today.weekday()) % 7

        if days_until_monday == 0:
            next_monday = today
        else:
            next_monday = today + timedelta(days=days_until_monday)

    start_date_for_form = next_monday.strftime("%Y-%m-%d")

    # =========================================================
    # PROCESS SUBMIT
    # =========================================================

    if request.method == "POST":

        print("POST RECEIVED")

        start_date_str = request.POST.get("start_date")

        if not start_date_str:
            messages.error(request, "Select a date")
            return redirect("views_sheetprint")

        start_date = datetime.strptime(
            start_date_str,
            "%Y-%m-%d"
        )

        # The selected date must be Monday
        if start_date.weekday() != 0:
            messages.error(request, "Must be Monday")
            return redirect("views_sheetprint")

        # =====================================================
        # SAVE THE MONDAY THAT WAS ACTUALLY SUBMITTED
        # =====================================================

        request.session["last_start_date"] = start_date_str

        # =====================================================
        # ALWAYS 7 DAYS
        # =====================================================

        end_date = start_date + timedelta(days=6)

        # =====================================================
        # GOOGLE SHEET HEADER
        # =====================================================

        sheet.update_cell(
            1,
            1,
            f"{start_date.strftime('%d %b %Y')} - "
            f"{end_date.strftime('%d %b %Y')}"
        )

        sheet.format(
            "A1",
            {
                "textFormat": {
                    "bold": True
                }
            }
        )

        # =====================================================
        # FILL 7 DAYS
        # =====================================================

        for i in range(1, 8):

            current_date = start_date + timedelta(days=i)

            if i < 7:

                sheet.update_cell(
                    2,
                    9 + i,
                    current_date.strftime("%d %b %Y")
                )

            else:

                sheet.update_cell(
                    2,
                    18,
                    current_date.strftime("%d %b %Y")
                )

        messages.success(
            request,
            "Google Sheet updated successfully!"
        )

        return redirect("final_views_sheets")

    # =========================================================
    # SHOW PAGE
    # =========================================================

    return render(
        request,
        "views_sheetprint.html",
        {
            "last_start_date": start_date_for_form,
            "trailer_counts": trailer_counts,
        }
    )


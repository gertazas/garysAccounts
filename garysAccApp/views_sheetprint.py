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

    if request.method == "POST":

        print("POST RECEIVED")

        start_date_str = request.POST.get("start_date")

        if not start_date_str:
            messages.error(request, "Select a date")
            return redirect("views_sheetprint")

        start_date = datetime.strptime(start_date_str, "%Y-%m-%d")

        if start_date.weekday() != 0:
            messages.error(request, "Must be Monday")
            return redirect("views_sheetprint")

        # ALWAYS 7 DAYS (since no bank holiday field exists)
        total_days = 7

        end_date = start_date + timedelta(days=6)

        # Header
        sheet.update_cell(
            1,
            1,
            f"{start_date.strftime('%d %b %Y')} - {end_date.strftime('%d %b %Y')}"
        )

        sheet.format("A1", {"textFormat": {"bold": True}})

        # Fill 7 days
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
                    18, current_date.strftime("%d %b %Y")
                )

        messages.success(request, "Google Sheet updated successfully!")

        return redirect("final_views_sheets")

    return render(request, "views_sheetprint.html")
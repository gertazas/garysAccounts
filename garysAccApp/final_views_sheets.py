# import re
# import os
# import gspread
# import time
# import math
# import random
# from django.shortcuts import render
# from google.oauth2.service_account import Credentials
# from google.auth.transport.requests import Request
# from googleapiclient.errors import HttpError
# from .models import TrailerSelection
# from django.template import Context, Template
# from .templatetags.custom_filters import get_index, get_random_number_70, get_random_number_50
# from django.http import JsonResponse, HttpResponse
# from .views_sheetprint import views_sheetprint
# from gspread.exceptions import APIError
# from .models import TrailerSelection
# from pathlib import Path
# from django.conf import settings
# from django.shortcuts import render, redirect
# from django.contrib import messages
# from django.http import JsonResponse


# SCOPE = [
#     "https://www.googleapis.com/auth/spreadsheets",
#     "https://www.googleapis.com/auth/drive.file",
#     "https://www.googleapis.com/auth/drive"
# ]

# SPREADSHEET_ID = '1MrGvUcus3F8fyGlqVvWYB-udybH0qNlq5JLQY2g_gMs'
# # Authorize Google Sheets
# creds = Credentials.from_service_account_file(
#     Path(settings.BASE_DIR) / "credentials.json",
#     scopes=SCOPE
# )
# client = gspread.authorize(creds)
# sheet = client.open_by_key(SPREADSHEET_ID).sheet1  # First sheet
# client = gspread.authorize(creds)
# spreadsheet = client.open_by_key(SPREADSHEET_ID)

# # Get the first worksheet in the spreadsheet
# worksheet = spreadsheet.get_worksheet(0)

# status_messages = []
# persistent_messages = []
# process_finished = False


# def print_status(*messages):
#     message = " ".join(str(item) for item in messages)

#     print(message, flush=True)

#     status_messages.append(message)

#     # Keep only the latest 10 normal messages
#     if len(status_messages) > 6:
#         status_messages.pop(0)


# def print_permanent_status(*messages):
#     message = " ".join(str(item) for item in messages)

#     print(message, flush=True)

#     persistent_messages.append(message)


# def get_status(request):

#     return JsonResponse({
#         "messages": status_messages,
#         "persistent_messages": persistent_messages,
#         "finished": process_finished,
#     })


# def clear_status(request):
#     global process_finished

#     status_messages.clear()
#     persistent_messages.clear()

#     process_finished = False

#     return JsonResponse({
#         "success": True
#     })

# def final_views_sheets(request):
#     trailer_counts = request.session.get("trailer_counts", {})
#     coffee_data = request.session.get("coffee_data", {})
#     return render(request, "final_views_sheets.html", {"trailer_counts": trailer_counts,
#                                                 "coffee_data": coffee_data, 
#                                                 "message": "Successful page load"})

# def safe_request(func, *args, **kwargs):
#     retries = 100

#     for attempt in range(retries):
#         try:
#             return func(*args, **kwargs)

#         except APIError as e:
#             if hasattr(e, "response") and e.response.status_code == 429:
#                 wait_time = 60 if attempt == retries - 1 else (2 ** attempt) * 5
#                 print_status(f"Quota exceeded. Waiting {wait_time}s...")
#                 time.sleep(wait_time)
#             else:
#                 raise

#         except HttpError as e:
#             if e.resp.status == 429:
#                 wait_time = 60 if attempt == retries - 1 else (2 ** attempt) * 5
#                 print_status(f"HttpError 429. Waiting {wait_time}s...")
#                 time.sleep(wait_time)
#             else:
#                 raise

#         except ConnectionAbortedError as e:
#             print_status(f"Connection aborted: {e}. Retrying in 60s...")
#             # time.sleep(60)

#     raise RuntimeError("Max retries exceeded")

#     return total_coffee, total_milkshake, total_remaining


# def process_day_trailers(day_total, trailer_selection, start_row, day_name, worksheet):

#     count = int(trailer_selection.trailers_count or 0)

#     print_status("FUNCTION ENTERED:", day_name)

#     if count == 0:
#         print("NO TRAILERS FOUND - USING DEFAULT 3 (DEBUG MODE)")
#         count = 3

#     # IMPORTANT FIX (percentage → decimal)
#     coffee_perc = float(trailer_selection.coffee_percentage or 0) / 100
#     milkshake_perc = float(trailer_selection.milkshake_percentage or 0) / 100

#     # distribution
#     if count == 4:
#         percentages = [0.55, 0.18, 0.16, 0.11]
#     elif count == 3:
#         percentages = [0.65, 0.21, 0.14]
#     elif count == 2:
#         percentages = [0.7, 0.3]
#     else:
#         percentages = [1.0]

#     trailers = []

#     # =========================
#     # CALCULATE
#     # =========================
#     for perc in percentages[:count]:
#         total = round(day_total * perc)

#         coffee = round(total * coffee_perc)
#         milkshake = round(total * milkshake_perc)

#         remaining = total - (coffee + milkshake)

#         trailers.append([total, coffee, milkshake, remaining])

#     # =========================
#     # FIX ROUNDING DIFFERENCE
#     # =========================
#     diff = day_total - sum(t[0] for t in trailers)
#     trailers[-1][0] += diff

#     # recompute last row
#     total = trailers[-1][0]
#     coffee = round(total * coffee_perc)
#     milkshake = round(total * milkshake_perc)
#     remaining = total - (coffee + milkshake)

#     trailers[-1] = [total, coffee, milkshake, remaining]

#     for i, t in enumerate(trailers):
#         row = start_row + i

#         # C = total, D = coffee, E = milkshake, F = remaining
#         safe_request(worksheet.update, f"C{row}:F{row}", [t])
    
#     print_status("Weekday:", day_name, ". Totals:", t )

#     return trailers

# def process_final_views_sheets(request):
    
#     global process_finished
#     process_finished = False

#     if getattr(request, "_processed_final_views_sheets", False):
#         print("Skipping redundant execution.")
#         return render(request, "final_views_sheets.html", {"message": "Skipped redundant execution."})

#     request._processed_final_views_sheets = True

#     print(f"Welcome to Gary Murphy's MoneyFlow Automation")
#     print(f"All data entries:\n")

#     creds = Credentials.from_service_account_file('credentials.json', scopes=SCOPE)

#     if not creds.valid:
#         if creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             creds.refresh(Request())

#     try:
#         client = gspread.authorize(creds)

#         # open spreadsheet safely
#         spreadsheet = safe_request(client.open_by_key, SPREADSHEET_ID)
#         # always use first tab (avoids Sheet1 naming errors)
#         def get_sheet():
#             return client.open_by_key(SPREADSHEET_ID).sheet1

#         def views_sheetprint(request):
#             sheet = get_sheet()

#         print_status("Sheet is ready! And the work begins...")
#         print("_____________________________")

#         def safe_float(value):
#             if value is None:
#                 return 0.0
#             if isinstance(value, (int, float)):
#                 return float(value)
#             value = str(value).replace("€", "").replace(",", "").strip()
#             return float(value) if value else 0.0
        
#         data = sheet.get_all_values()

#         def get(r, c):
#             try:
#                 return data[r - 1][c - 1]
#             except IndexError:
#                 return ""
#         # =========================
#         # SUMS
#         # =========================
#         total_sum_col10 = round(sum(safe_float(get(r, 10)) for r in range(3, 17)), 2)
#         total_sum_col11 = round(sum(safe_float(get(r, 11)) for r in range(3, 17)), 2)
#         total_sum_col12 = round(sum(safe_float(get(r, 12)) for r in range(3, 17)), 2)
#         total_sum_col13 = round(sum(safe_float(get(r, 13)) for r in range(3, 17)), 2)
#         total_sum_col18 = round(sum(safe_float(get(r, 18)) for r in range(3, 23)), 2)

#         total_sum_wages = sum(safe_float(get(r, 10)) for r in range(22, 38))
#         total_sum_receipts = sum(safe_float(get(r, 11)) for r in range(22, 38))
#         print_status('total_sum_col10...13, and 18:', total_sum_col10, total_sum_col11,total_sum_col12,  total_sum_col13, '+', total_sum_col18)
        
#         # =========================
#         # WEEK VALUES
#         # =========================
#         week_values = [
#             total_sum_col10,
#             total_sum_col11,
#             total_sum_col12,
#             total_sum_col13,
#             total_sum_col18
#         ]

#         week_statements_sum = round(sum(week_values), 2)
#         print_permanent_status('Week statements sum:', week_statements_sum, '€\n')

#         safe_request(worksheet.update_cell, 38, 10, total_sum_wages)
#         safe_request(worksheet.update_cell, 18, 17, total_sum_wages)
#         safe_request(worksheet.update_cell, 38, 11, total_sum_receipts)

#         # Update the total sums to row 17 in columns 10, 11, 12, and 13
#         safe_request(worksheet.update_cell, 17, 10, total_sum_col10)
#         safe_request(worksheet.update_cell, 17, 11, total_sum_col11)
#         safe_request(worksheet.update_cell, 17, 12, total_sum_col12)
#         safe_request(worksheet.update_cell, 17, 13, total_sum_col13)
#         # Update the total sum to row 14 in column 18
#         safe_request(worksheet.update_cell, 23, 18, total_sum_col18)

#         print_status(f'All good, loading more info...')

#         friday = round(total_sum_col18 * 0.33 + random.randint(0, 50), 2)
#         saturday = round(total_sum_col18 * 0.45 + random.randint(0, 70), 2)
#         sunday = round(total_sum_col18 - friday - saturday, 2)

#         safe_request(worksheet.update_cell, 17, 14, friday)
#         safe_request(worksheet.update_cell, 17, 15, saturday)
#         safe_request(worksheet.update_cell, 17, 16, sunday)

#         print_status("Saturday:", saturday)
#         print_status("Friday:", friday)
#         print_status("Sunday:", sunday)

#         total = round(total_sum_wages + total_sum_receipts + week_statements_sum, 2)
#         safe_request(worksheet.update_cell, 17, 17, week_statements_sum)
#         safe_request(worksheet.update_cell, 18, 17, total_sum_wages)
#         safe_request(worksheet.update_cell, 19, 17, total_sum_receipts)
#         safe_request(worksheet.update_cell, 20, 17, total)
        
#         moneydown = (total + random.randrange(5, 15)) - total

#         cashtotal = round(total + moneydown)
#         cashdown = round(cashtotal - total, 2)

#         safe_request(worksheet.update_cell, 34, 2, cashtotal)
#         safe_request(worksheet.update_cell, 35, 2, total)
#         safe_request(worksheet.update_cell, 36, 2, cashdown)
#         print_permanent_status('Cash total:', cashtotal, '€', 'Cashdown:', cashdown, '€')
#         print_permanent_status("Total:", total, '€')

#         expenses_cash = float(total) - float(week_statements_sum)
#         expenses_cash = round(expenses_cash, 2)
#         print_status('Expenses_cash: €', expenses_cash)
        
#         #Weeks totals:  Add 5% of expenses_cash

#         def expenses_cash_added(sum_column, percentage):
#             if sum_column == 0:
#                 return 0
#             if sum_column < 100:
#                 return sum_column
#             return round(sum_column + expenses_cash * percentage)
        
#         monday = expenses_cash_added(total_sum_col10, 0.05)
#         tuesday = expenses_cash_added(total_sum_col11, 0.05)
#         wednesday = expenses_cash_added(total_sum_col12, 0.07)
#         thursday = expenses_cash_added(total_sum_col13, 0.13)
#         friday = expenses_cash_added(friday, 0.22)
#         sunday = expenses_cash_added(sunday, 0.18)
#         # # Monday total
#         # monday = (0 if total_sum_col10 == 0 else total_sum_col10 if total_sum_col10 < 100 else round(float(expenses_cash * 0.05) + total_sum_col10))

#         # #Tuesday total
#         # tuesday = (0 if total_sum_col11 == 0 else total_sum_col11 if total_sum_col11 < 100 else round(float(expenses_cash * 0.05)+ total_sum_col11))

#         # # Wednesday total
#         # wednesday = (0 if total_sum_col12 == 0 else total_sum_col12 if total_sum_col12 < 100 else round(float(expenses_cash * 0.07) + total_sum_col12))
        
#         # # Thursday total
#         # thursday = (0 if total_sum_col13 == 0 else total_sum_col13 if total_sum_col13 < 100 else round(float(expenses_cash * 0.13) + total_sum_col13))

#         # # Friday total
#         # friday = (0 if friday == 0 else friday if friday < 100 else round(float(expenses_cash * 0.22) + friday))

#         # # Sunday total
#         # sunday = (0 if saturday == 0 else saturday if saturday < 100 else round(float(expenses_cash * 0.18) + sunday))

#         # Saturday total
#         saturday = cashtotal - monday - tuesday - wednesday - thursday - friday - sunday
#         # time.sleep(60)
#         safe_request(worksheet.update_cell, 5, 2, monday)
#         safe_request(worksheet.update_cell, 9, 2, tuesday)
#         safe_request(worksheet.update_cell, 13, 2, wednesday)
#         safe_request(worksheet.update_cell, 18, 2, thursday)
#         safe_request(worksheet.update_cell, 23, 2, friday)
#         safe_request(worksheet.update_cell, 28, 2, saturday)
#         safe_request(worksheet.update_cell, 33, 2, sunday)

#         print_permanent_status(
#                 'Monday: ', monday, '€\n',
#                 'Tuesday: ', tuesday, ' €\n',
#                 'Wednesday: ', wednesday, ' €\n',
#                 'Thursday: ', thursday, ' €\n',
#                 'Friday: ', friday, ' €\n',
#                 'Saturday: ', saturday, ' €\n',
#                 'Sunday: ', sunday, ' €\n',
#                  )

#         def ensure_days():
#             for day in WorkDay.objects.all():
#                 TrailerSelection.objects.get_or_create(day=day)

#         days_data = {
#             "Mon": monday,
#             "Tue": tuesday,
#             "Wed": wednesday,
#             "Thu": thursday,
#             "Fri": friday,
#             "Sat": saturday,
#             "Sun": sunday,
#         }

#         row_map = {
#             "Mon": 2,
#             "Tue": 6,
#             "Wed": 10,
#             "Thu": 14,
#             "Fri": 19,
#             "Sat": 24,
#             "Sun": 29,
#         }

#         # =====================================================
#         # DB CHECK
#         # =====================================================
#         queryset = TrailerSelection.objects.select_related("day").all()
#         print_status('queryset:', queryset)
#         print_status("DB COUNT:", queryset.count())

#         if queryset.count() == 0:
#             return render(request, "final_views_sheets.html", {
#                 "message": "No data in database"
#             })

#         total_week_coffee = 0
#         total_week_milkshake = 0
#         total_week_remaining = 0
#         # time.sleep(60)
#         for item in queryset:

#             day_code = item.day.day
#             print_status("Processing:", day_code)
#             print_status("DB VALUE:", day_code, item.trailers_count)

#             if day_code not in days_data:
#                 print_status("SKIP:", day_code)
#                 continue

#             print_status("CALLING FUNCTION:", day_code)

#             process_day_trailers(
#                 day_total=days_data[day_code],
#                 trailer_selection=item,
#                 start_row=row_map[day_code],
#                 day_name=day_code,
#                 worksheet=worksheet
#             )

#             trailers = process_day_trailers(
#                 day_total=days_data[day_code],
#                 trailer_selection=item,
#                 start_row=row_map[day_code],
#                 day_name=day_code,
#                 worksheet=worksheet
#             )
#             for t in trailers:
#                 total_week_coffee += t[1]
#                 total_week_milkshake += t[2]
#                 total_week_remaining += t[3]
#             # time.sleep(60)
#             safe_request(worksheet.update_cell, 34, 4, total_week_coffee)
#             safe_request(worksheet.update_cell, 34, 5, total_week_milkshake)
#             safe_request(worksheet.update_cell, 34, 6, total_week_remaining)
#         process_finished = True
#         print_permanent_status("Process finished successfully.")
#         return render(request, "final_views_sheets.html", {"message": "Success!"})

#     except APIError as e:
#         print_status(f"Google Sheets API Error: {str(e)}")
#         return render(request, "final_views_sheets.html", {"message": f"Google Sheets API Error: {str(e)}"})

#     except HttpError as e:
#         print_status(f"Google API HttpError: {str(e)}")
#         return render(request, "final_views_sheets.html", {"message": f"Google API HttpError: {str(e)}"})

#     except ConnectionAbortedError as e:
#         print_status(f"Connection Aborted Error: {str(e)}")
#         return render(request, "final_views_sheets.html", {"message": f"Connection Aborted Error: {str(e)}"})

#     except Exception as e:
#         print_status(f"Unexpected Error: {str(e)}")
#         return render(request, "final_views_sheets.html", {"message": f"Unexpected Error: {str(e)}"})

# END OF ORIGINAL COD ETHATS WORKING WITHIUT SCHOOL ORDER THAT GOES JUST TO ICECREAM COLUMN



import re
import os
import gspread
import time
import math
import random
from django.shortcuts import render
from google.oauth2.service_account import Credentials
from google.auth.transport.requests import Request
from googleapiclient.errors import HttpError
from .models import TrailerSelection
from django.template import Context, Template
from .templatetags.custom_filters import get_index, get_random_number_70, get_random_number_50, get_random_number_12
from django.http import JsonResponse, HttpResponse
from .views_sheetprint import views_sheetprint
from gspread.exceptions import APIError
from .models import TrailerSelection
from pathlib import Path
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
import traceback


SCOPE = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/drive"
]

SPREADSHEET_ID = '1MrGvUcus3F8fyGlqVvWYB-udybH0qNlq5JLQY2g_gMs'
# Authorize Google Sheets
creds = Credentials.from_service_account_file(
    Path(settings.BASE_DIR) / "credentials.json",
    scopes=SCOPE
)
client = gspread.authorize(creds)
sheet = client.open_by_key(SPREADSHEET_ID).sheet1  # First sheet
client = gspread.authorize(creds)
spreadsheet = client.open_by_key(SPREADSHEET_ID)

# Get the first worksheet in the spreadsheet
worksheet = spreadsheet.get_worksheet(0)

status_messages = []
persistent_messages = []
process_finished = False


def print_status(*messages):
    message = " ".join(str(item) for item in messages)

    print(message, flush=True)

    status_messages.append(message)

    # Keep only the latest 10 normal messages
    if len(status_messages) > 6:
        status_messages.pop(0)


def print_permanent_status(*messages):
    message = " ".join(str(item) for item in messages)

    print(message, flush=True)

    persistent_messages.append(message)


def get_status(request):

    return JsonResponse({
        "messages": status_messages,
        "persistent_messages": persistent_messages,
        "finished": process_finished,
    })


def clear_status(request):
    global process_finished

    status_messages.clear()
    persistent_messages.clear()

    process_finished = False

    return JsonResponse({
        "success": True
    })

def final_views_sheets(request):
    trailer_counts = request.session.get("trailer_counts", {})
    coffee_data = request.session.get("coffee_data", {})
    return render(request, "final_views_sheets.html", {"trailer_counts": trailer_counts,
                                                "coffee_data": coffee_data, 
                                                "message": "Successful page load"})

def safe_request(func, *args, **kwargs):
    retries = 100

    for attempt in range(retries):
        try:
            return func(*args, **kwargs)

        except APIError as e:
            if hasattr(e, "response") and e.response.status_code == 429:
                wait_time = 60 if attempt == retries - 1 else (2 ** attempt) * 5
                print_status(f"Quota exceeded. Waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise

        except HttpError as e:
            if e.resp.status == 429:
                wait_time = 60 if attempt == retries - 1 else (2 ** attempt) * 5
                print_status(f"HttpError 429. Waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise

        except ConnectionAbortedError as e:
            print_status(f"Connection aborted: {e}. Retrying in 60s...")
            # time.sleep(60)

    raise RuntimeError("Max retries exceeded")

    return total_coffee, total_milkshake, total_remaining



def process_day_trailers(day_total, trailer_selection, start_row, day_name, worksheet):

    count = int(trailer_selection.trailers_count or 0)

    if count == 0:
        print("NO TRAILERS FOUND - USING DEFAULT 3 (DEBUG MODE)")
        count = 3

    coffee_perc = float(trailer_selection.coffee_percentage or 0) / 100
    milkshake_perc = float(trailer_selection.milkshake_percentage or 0) / 100

    # Distribution
    if count == 4:
        percentages = [0.55, 0.18, 0.16, 0.11]
    elif count == 3:
        percentages = [0.65, 0.21, 0.14]
    elif count == 2:
        percentages = [0.7, 0.3]
    else:
        percentages = [1.0]

    trailers = []

    # =========================
    # 1. CALCULATE BASE VALUES
    # =========================
    for perc in percentages[:count]:

        total = round(day_total * perc)

        coffee = round(total * coffee_perc)
        milkshake = round(total * milkshake_perc)

        remaining = total - (coffee + milkshake)

        trailers.append([total, coffee, milkshake, remaining])
        
    # =========================
    # 2. FIX ROUNDING DIFFERENCE
    # =========================
    diff = day_total - sum(t[0] for t in trailers)

    trailers[-1][0] += diff

    # Recalculate the last trailer BEFORE adding random amounts.
    total = trailers[-1][0]

    coffee = round(total * coffee_perc)
    milkshake = round(total * milkshake_perc)
    remaining = total - (coffee + milkshake)

    trailers[-1] = [total, coffee, milkshake, remaining]
    
    # =========================
    # 3. ADD RANDOM TO EVERY TRAILER
    # =========================
    for t in trailers:

        random_coffee = random.randint(0, 12)
        random_milkshake = random.randint(0, 12)

        t[1] += random_coffee
        t[2] += random_milkshake

        # Recalculate remaining after random additions.
        t[3] = t[0] - (t[1] + t[2])

        print_status(
            "RANDOM ADDED:",
            day_name,
            "Coffee:", random_coffee,
            "Milkshake:", random_milkshake
        )

    # =========================
    # 4. UPDATE GOOGLE SHEETS
    # =========================
    for i, t in enumerate(trailers):

        row = start_row + i

        print_status(
            f"DEBUG: Day: {day_name} "
            f"Start row: {start_row} "
            f"Trailer index: {i} "
            f"Trailer data: {t}"
        )


        # C = total, D = coffee, E = milkshake, F = remaining
        safe_request(
            worksheet.update,
            f"C{row}:F{row}",
            [t],
            value_input_option="USER_ENTERED"
        )

        # print_status(
        #     "SHEET UPDATED:",
        #     day_name,
        #     "Row:", row,
        #     "Values:", t
        # )

    return trailers


def process_final_views_sheets(request):
    
    global process_finished
    process_finished = False

    if getattr(request, "_processed_final_views_sheets", False):
        print("Skipping redundant execution.")
        return render(request, "final_views_sheets.html", {"message": "Skipped redundant execution."})

    request._processed_final_views_sheets = True

    print(f"Welcome to Gary Murphy's MoneyFlow Automation")
    print(f"All data entries:\n")

    creds = Credentials.from_service_account_file('credentials.json', scopes=SCOPE)

    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            creds.refresh(Request())

    try:
        client = gspread.authorize(creds)

        # open spreadsheet safely
        spreadsheet = safe_request(client.open_by_key, SPREADSHEET_ID)
        # always use first tab (avoids Sheet1 naming errors)
        def get_sheet():
            return client.open_by_key(SPREADSHEET_ID).sheet1

        def views_sheetprint(request):
            sheet = get_sheet()

        print_status("Sheet is ready! And the work begins...")
        print("_____________________________")

        def safe_float(value):
            if value is None:
                return 0.0
            if isinstance(value, (int, float)):
                return float(value)
            value = str(value).replace("€", "").replace(",", "").strip()
            return float(value) if value else 0.0
        
        data = sheet.get_all_values()

        def get(r, c):
            try:
                return data[r - 1][c - 1]
            except IndexError:
                return ""
        # =========================
        # SUMS
        # =========================
        total_sum_col10 = round(sum(safe_float(get(r, 10)) for r in range(3, 14)), 2)
        total_sum_col11 = round(sum(safe_float(get(r, 11)) for r in range(3, 14)), 2)
        total_sum_col12 = round(sum(safe_float(get(r, 12)) for r in range(3, 14)), 2)
        total_sum_col13 = round(sum(safe_float(get(r, 13)) for r in range(3, 14)), 2)
        total_sum_col18 = round(sum(safe_float(get(r, 18)) for r in range(3, 23)), 2)

        total_sum_wages = sum(safe_float(get(r, 10)) for r in range(22, 38))
        total_sum_receipts = sum(safe_float(get(r, 11)) for r in range(22, 38))
        print_status('sum_cols:', total_sum_col10, total_sum_col11,total_sum_col12,  total_sum_col13, total_sum_col18)
        
        # =========================
        # WEEK VALUES
        # =========================
        week_values = [
            total_sum_col10,
            total_sum_col11,
            total_sum_col12,
            total_sum_col13,
            total_sum_col18
        ]

        week_statements_sum = round(sum(week_values), 2)
        print_permanent_status('Week statements sum:', week_statements_sum, '€\n')

        safe_request(worksheet.update_cell, 38, 10, total_sum_wages)
        safe_request(worksheet.update_cell, 18, 17, total_sum_wages)
        safe_request(worksheet.update_cell, 38, 11, total_sum_receipts)

        # Update the total sums to row 17 in columns 10, 11, 12, and 13
        safe_request(worksheet.update_cell, 17, 10, total_sum_col10)
        safe_request(worksheet.update_cell, 17, 11, total_sum_col11)
        safe_request(worksheet.update_cell, 17, 12, total_sum_col12)
        safe_request(worksheet.update_cell, 17, 13, total_sum_col13)
        # Update the total sum to row 14 in column 18
        safe_request(worksheet.update_cell, 23, 18, total_sum_col18)

        print_status(f'All good, loading more info...')

        friday = round(total_sum_col18 * 0.33 + random.randint(0, 50), 2)
        saturday = round(total_sum_col18 * 0.45 + random.randint(0, 70), 2)
        sunday = round(total_sum_col18 - friday - saturday, 2)

        safe_request(worksheet.update_cell, 17, 14, friday)
        safe_request(worksheet.update_cell, 17, 15, saturday)
        safe_request(worksheet.update_cell, 17, 16, sunday)

        print_status("Saturday:", saturday)
        print_status("Friday:", friday)
        print_status("Sunday:", sunday)

        total = round(total_sum_wages + total_sum_receipts + week_statements_sum, 2)
        safe_request(worksheet.update_cell, 17, 17, week_statements_sum)
        safe_request(worksheet.update_cell, 18, 17, total_sum_wages)
        safe_request(worksheet.update_cell, 19, 17, total_sum_receipts)
        safe_request(worksheet.update_cell, 20, 17, total)
        
        moneydown = (total + random.randrange(5, 15)) - total

        cashtotal = round(total + moneydown)
        cashdown = round(cashtotal - total, 2)

        safe_request(worksheet.update_cell, 34, 2, cashtotal)
        safe_request(worksheet.update_cell, 35, 2, total)
        safe_request(worksheet.update_cell, 36, 2, cashdown)
        print_permanent_status('Cash total:', cashtotal, '€', 'Cashdown:', cashdown, '€')
        print_permanent_status("Total:", total, '€')

        DAY_CONFIG = {
            "Mon": {
                "23_percent_rows": [2, 3, 4],
                "23_percent_payments": [0, 0, 0],
                "school_payments": [0, 0, 0],  # Initialize with zeros for Monday
                "summary_column": 10,  # J
            },
            "Tue": {
                "23_percent_rows": [6, 7, 8],
                "23_percent_payments": [0, 0, 0],
                "school_payments": [0, 0, 0],  # Initialize with zeros for Tuesday
                "summary_column": 11,  # K
            },
            "Wed": {
                "23_percent_rows": [10, 11, 12],
                "23_percent_payments": [0, 0, 0],
                "school_payments": [0, 0, 0],  # Initialize with zeros for Wednesday
                "summary_column": 12,  # L
            },
            "Thu": {
                "23_percent_rows": [14, 15, 16],
                "23_percent_payments": [0, 0, 0],
                "school_payments": [0, 0, 0],  # Initialize with zeros for Thursday
                "summary_column": 13,  # M
            },
            "Fri": {
                "23_percent_rows": [19, 20, 21],
                "23_percent_payments": [0, 0, 0],
                "school_payments": [0, 0, 0],  # Initialize with zeros for Friday
                "summary_column": 14,  # N
            },
            "Sat": {
                "23_percent_rows": [24, 25, 26],
                "23_percent_payments": [0, 0, 0],
                "school_payments": [0, 0, 0],  # Initialize with zeros for Saturday
                "summary_column": 15,  # O
            },
            "Sun": {
                "23_percent_rows": [29, 30, 31],
                "23_percent_payments": [0, 0, 0],
                "school_payments": [0, 0, 0],  # Initialize with zeros for Sunday
                "summary_column": 16,  # P
            },
        }


        expenses_cash = float(total) - float(week_statements_sum)
        expenses_cash = round(expenses_cash, 2)
        print_status('Expenses_cash: €', expenses_cash)
        
        #Weeks totals:  Add 5% of expenses_cash

        def expenses_cash_added(sum_column, percentage):
            if sum_column == 0:
                return 0
            if sum_column < 100:
                return sum_column
            return round(sum_column + expenses_cash * percentage)
        all_days_totals = []
        monday = expenses_cash_added(total_sum_col10, 0.05)
        all_days_totals.append(monday)
        tuesday = expenses_cash_added(total_sum_col11, 0.05)
        all_days_totals.append(tuesday)
        wednesday = expenses_cash_added(total_sum_col12, 0.07)
        all_days_totals.append(wednesday)
        thursday = expenses_cash_added(total_sum_col13, 0.13)
        all_days_totals.append(thursday)
        friday = expenses_cash_added(friday, 0.22)
        all_days_totals.append(friday)
        sunday = expenses_cash_added(sunday, 0.18)
        all_days_totals.append(sunday)

        # DAY_CONFIG[day_code]["remaining"] = 0
        
        all_tailers_totals = []
        
        # # Monday total
        # monday = (0 if total_sum_col10 == 0 else total_sum_col10 if total_sum_col10 < 100 else round(float(expenses_cash * 0.05) + total_sum_col10))

        # #Tuesday total
        # tuesday = (0 if total_sum_col11 == 0 else total_sum_col11 if total_sum_col11 < 100 else round(float(expenses_cash * 0.05)+ total_sum_col11))

        # # Wednesday total
        # wednesday = (0 if total_sum_col12 == 0 else total_sum_col12 if total_sum_col12 < 100 else round(float(expenses_cash * 0.07) + total_sum_col12))
        
        # # Thursday total
        # thursday = (0 if total_sum_col13 == 0 else total_sum_col13 if total_sum_col13 < 100 else round(float(expenses_cash * 0.13) + total_sum_col13))

        # # Friday total
        # friday = (0 if friday == 0 else friday if friday < 100 else round(float(expenses_cash * 0.22) + friday))

        # # Sunday total
        # sunday = (0 if saturday == 0 else saturday if saturday < 100 else round(float(expenses_cash * 0.18) + sunday))

        # Saturday total
        saturday = cashtotal - monday - tuesday - wednesday - thursday - friday - sunday
        
        safe_request(worksheet.update_cell, 5, 2, monday)
        safe_request(worksheet.update_cell, 9, 2, tuesday)
        safe_request(worksheet.update_cell, 13, 2, wednesday)
        safe_request(worksheet.update_cell, 18, 2, thursday)
        safe_request(worksheet.update_cell, 23, 2, friday)
        safe_request(worksheet.update_cell, 28, 2, saturday)
        safe_request(worksheet.update_cell, 33, 2, sunday)

        print_permanent_status(
                'Monday: ', monday, '€\n',
                'Tuesday: ', tuesday, ' €\n',
                'Wednesday: ', wednesday, ' €\n',
                'Thursday: ', thursday, ' €\n',
                'Friday: ', friday, ' €\n',
                'Saturday: ', saturday, ' €\n',
                'Sunday: ', sunday, ' €\n',
                 )

        def ensure_days():
            for day in WorkDay.objects.all():
                TrailerSelection.objects.get_or_create(day=day)


        days_data = {
            "Mon": monday,
            "Tue": tuesday,
            "Wed": wednesday,
            "Thu": thursday,
            "Fri": friday,
            "Sat": saturday,
            "Sun": sunday,
        }

        row_map = {
            "Mon": 2,
            "Tue": 6,
            "Wed": 10,
            "Thu": 14,
            "Fri": 19,
            "Sat": 24,
            "Sun": 29,
        }

        # =====================================================
        # DB CHECK
        # =====================================================
        queryset = TrailerSelection.objects.select_related("day").all()


        if queryset.count() == 0:
            return render(request, "final_views_sheets.html", {
                "message": "No data in database"
            })

        total_week_coffee = 0
        total_week_milkshake = 0
        total_week_remaining = 0

        for item in queryset:

            day_code = item.day.day

            print_status("Processing:", day_code)

            if day_code not in days_data:
                continue

            trailers = process_day_trailers(
                day_total=days_data[day_code],
                trailer_selection=item,
                start_row=row_map[day_code],
                day_name=day_code,
                worksheet=worksheet
            )

            for i, t in enumerate(trailers):

                total_week_coffee += t[1]
                total_week_milkshake += t[2]
                total_week_remaining += t[3]

                current_row = row_map[day_code] + i

                if current_row in DAY_CONFIG[day_code]["23_percent_rows"]:

                    position = DAY_CONFIG[day_code]["23_percent_rows"].index(current_row)

                    DAY_CONFIG[day_code]["23_percent_payments"][position] = t[1]


        # ==================================================
        # ADD SCHOOL PAYMENTS TO COLUMNS C AND F
        # ==================================================

        school_values = safe_request(worksheet.get, "J14:P16")

        for day_name, config in DAY_CONFIG.items():

            col_index = config["summary_column"] - 10

            for row_index in range(3):
                
                current_row = row_map[day_name] + row_index

                # Read existing column F.
                old_f_value = safe_float(
                    safe_request(worksheet.cell, current_row, 6).value
                )

                # Read existing column C.
                old_c_value = safe_float(
                    safe_request(worksheet.cell, current_row, 3).value
                )

                # Read school payment.
                school_amount = safe_float(
                    school_values[row_index][col_index]
                    if len(school_values) > row_index
                    and len(school_values[row_index]) > col_index
                    else 0
                )

                config["school_payments"][row_index] = school_amount

                # Calculate new values.
                new_f_value = old_f_value + school_amount
                new_c_value = old_c_value + school_amount
                # Update column F.
                safe_request(
                    worksheet.update_cell,
                    current_row,
                    6,
                    new_f_value
                )

                # Update column C.
                safe_request(
                    worksheet.update_cell,
                    current_row,
                    3,
                    new_c_value
                )

                print_status(
                    "DAY:", day_name,
                    "ROW:", current_row,
                    "SCHOOL:", school_amount,
                    "OLD C:", old_c_value,
                    "NEW C:", new_c_value,
                    "OLD F:", old_f_value,
                    "NEW F:", new_f_value
                )

        all_school_payments = []        
        
        # Calculate school payments separately for each day.
        monday_school = sum(DAY_CONFIG["Mon"]["school_payments"])
        all_school_payments.append(monday_school)
        tuesday_school = sum(DAY_CONFIG["Tue"]["school_payments"])
        all_school_payments.append(tuesday_school)
        wednesday_school = sum(DAY_CONFIG["Wed"]["school_payments"])
        all_school_payments.append(wednesday_school)
        thursday_school = sum(DAY_CONFIG["Thu"]["school_payments"])
        all_school_payments.append(thursday_school)
        friday_school = sum(DAY_CONFIG["Fri"]["school_payments"])
        all_school_payments.append(friday_school)
        saturday_school = sum(DAY_CONFIG["Sat"]["school_payments"])
        all_school_payments.append(saturday_school)
        sunday_school = sum(DAY_CONFIG["Sun"]["school_payments"])
        all_school_payments.append(sunday_school)

        new_value_for_b_sum = sum(all_school_payments)

        # ==========================================================
        # UPDATE WEEKLY TOTALS ONCE
        # ==========================================================

        safe_request(worksheet.update_cell, 5, 2, monday + monday_school)
        safe_request(worksheet.update_cell, 9, 2, tuesday + tuesday_school)
        safe_request(worksheet.update_cell, 13, 2, wednesday + wednesday_school)
        safe_request(worksheet.update_cell, 18, 2, thursday + thursday_school)
        safe_request(worksheet.update_cell, 23, 2, friday + friday_school)
        safe_request(worksheet.update_cell, 28, 2, saturday + saturday_school)
        safe_request(worksheet.update_cell, 33, 2, sunday + sunday_school)

        safe_request(worksheet.update_cell, 17, 17, week_statements_sum + new_value_for_b_sum)
        safe_request(worksheet.update_cell, 20, 17, total + new_value_for_b_sum)
        safe_request(worksheet.update_cell, 34, 2, cashtotal + new_value_for_b_sum)
        safe_request(worksheet.update_cell, 35, 2, total + new_value_for_b_sum)

        safe_request(worksheet.update_cell, 17, 10, total_sum_col10 + monday_school)
        safe_request(worksheet.update_cell, 17, 11, total_sum_col11 + tuesday_school)
        safe_request(worksheet.update_cell, 17, 12, total_sum_col12 + wednesday_school)
        safe_request(worksheet.update_cell, 17, 13, total_sum_col13 + thursday_school)

        # Columns N, O, P correspond to 14, 15, 16

        old_value_fri = safe_float(
            safe_request(worksheet.cell, 17, 14).value
        )

        safe_request(
            worksheet.update_cell,
            17,
            14,
            old_value_fri + friday_school
        )

        old_value_sat = safe_float(
            safe_request(worksheet.cell, 17, 15).value
        )

        safe_request(
            worksheet.update_cell,
            17,
            15,
            old_value_sat + saturday_school
        )

        old_value_sun = safe_float(
            safe_request(worksheet.cell, 17, 16).value
        )

        safe_request(
            worksheet.update_cell,
            17,
            16,
            old_value_sun + sunday_school
        )


        print_permanent_status(
            'Monday: ', monday, '€\n',
            'Tuesday: ', tuesday, ' €\n',
            'Wednesday: ', wednesday, ' €\n',
            'Thursday: ', thursday, ' €\n',
            'Friday: ', friday, ' €\n',
            'Saturday: ', saturday, ' €\n',
            'Sunday: ', sunday, ' €\n',
        )

        # Update weekly totals.
        safe_request(worksheet.update_cell, 34, 4, total_week_coffee)
        safe_request(worksheet.update_cell, 34, 5, total_week_milkshake)
        safe_request(worksheet.update_cell, 34, 6, total_week_remaining + new_value_for_b_sum)

        process_finished = True

        print_permanent_status("Process finished successfully.")
        return render(request, "final_views_sheets.html", {"message": "Success!"})

    except APIError as e:
        print_status(f"Google Sheets API Error: {str(e)}")
        return render(request, "final_views_sheets.html", {"message": f"Google Sheets API Error: {str(e)}"})

    except HttpError as e:
        print_status(f"Google API HttpError: {str(e)}")
        return render(request, "final_views_sheets.html", {"message": f"Google API HttpError: {str(e)}"})

    except ConnectionAbortedError as e:
        print_status(f"Connection Aborted Error: {str(e)}")
        return render(request, "final_views_sheets.html", {"message": f"Connection Aborted Error: {str(e)}"})

    
    except Exception as e:
        error_details = traceback.format_exc()

        print_status(f"Unexpected Error: {str(e)}")
        print_status(f"FULL ERROR DETAILS:\n{error_details}")

        return render(
            request,
            "final_views_sheets.html",
            {
                "message": f"Unexpected Error: {str(e)}",
                "error_details": error_details,
            }
        )

# END OF ORIGINAL COD ETHATS WORKING WITH SCHOOL ORDER THAT GOES JUST TO ICECREAM COLUMN








# def process_day_trailers(day_total, trailer_selection, start_row, day_name, worksheet):

#     count = int(trailer_selection.trailers_count or 0)

#     print_status("FUNCTION ENTERED:", day_name)

#     if count == 0:
#         print("NO TRAILERS FOUND - USING DEFAULT 3 (DEBUG MODE)")
#         count = 3

#     # IMPORTANT FIX (percentage → decimal)
#     coffee_perc = float(trailer_selection.coffee_percentage or 0) / 100
#     milkshake_perc = float(trailer_selection.milkshake_percentage or 0) / 100

#     # distribution
#     if count == 4:
#         percentages = [0.55, 0.18, 0.16, 0.11]
#     elif count == 3:
#         percentages = [0.65, 0.21, 0.14]
#     elif count == 2:
#         percentages = [0.7, 0.3]
#     else:
#         percentages = [1.0]

#     trailers = []

#     # =========================
#     # CALCULATE
#     # =========================
#     for perc in percentages[:count]:
#         total = round(day_total * perc)

#         coffee = round(total * coffee_perc)
#         milkshake = round(total * milkshake_perc)

#         remaining = total - (coffee + milkshake)

#         trailers.append([total, coffee, milkshake, remaining])
#     total = trailers[-1][0]
#     coffee = round(total * coffee_perc)
#     milkshake = round(total * milkshake_perc)
#     remaining = total - (coffee + milkshake)

#     trailers[-1] = [total, coffee, milkshake, remaining]

#     for i, t in enumerate(trailers):
#         row = start_row + i

#         # C = total, D = coffee, E = milkshake, F = remaining
#         safe_request(worksheet.update, f"C{row}:F{row}", [t])

#     # =========================
#     # FIX ROUNDING DIFFERENCE
#     # =========================
#     diff = day_total - sum(t[0] for t in trailers)
#     trailers[-1][0] += diff

#     # recompute last rowheet.update, f"C{row}:F{row}", [t])
    
#     if day_name in DAY_CONFIG:
#         DAY_CONFIG[day_name]["school_payments"] = [
#             t[3] for t in trailers
#         ]

#     print_status("Weekday:", day_name, ". Totals:", t )

#     return trailers

# def process_final_views_sheets(request):
    
#     global process_finished
#     process_finished = False

#     if getattr(request, "_processed_final_views_sheets", False):
#         print("Skipping redundant execution.")
#         return render(request, "final_views_sheets.html", {"message": "Skipped redundant execution."})

#     request._processed_final_views_sheets = True

#     print(f"Welcome to Gary Murphy's MoneyFlow Automation")
#     print(f"All data entries:\n")

#     creds = Credentials.from_service_account_file('credentials.json', scopes=SCOPE)

#     if not creds.valid:
#         if creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             creds.refresh(Request())

#     try:
#         client = gspread.authorize(creds)

#         # open spreadsheet safely
#         spreadsheet = safe_request(client.open_by_key, SPREADSHEET_ID)
#         # always use first tab (avoids Sheet1 naming errors)
#         def get_sheet():
#             return client.open_by_key(SPREADSHEET_ID).sheet1

#         def views_sheetprint(request):
#             sheet = get_sheet()

#         print_status("Sheet is ready! And the work begins...")
#         print("_____________________________")

#         def safe_float(value):
#             if value is None:
#                 return 0.0
#             if isinstance(value, (int, float)):
#                 return float(value)
#             value = str(value).replace("€", "").replace(",", "").strip()
#             return float(value) if value else 0.0
        
#         data = sheet.get_all_values()

#         def read_cell(worksheet, row, column):
#             value = safe_request(
#                 worksheet.cell,
#                 row,
#                 column,
#             ).value

#             return safe_float(value)


#         def write_cell(worksheet, row, column, value):
#             safe_request(
#                 worksheet.update_cell,
#                 row,
#                 column,
#                 value,
#             )

#         # ---------------------------------------------------------

#         TRAILER_AMOUNTS = {
#             day_name: {
#                 "school_payments": config["school_payments"],
#                 "23_percent_rows": config["23_percent_rows"],
#                 "summary_column": config["summary_column"],
#                 }
            
#             for day_name, config in DAY_CONFIG.items()
#         }

#         def get(r, c):
#             try:
#                 return data[r - 1][c - 1]
#             except IndexError:
#                 return ""
#         # =========================
#         # SUMS
#         # =========================
#         total_sum_col10 = round(sum(safe_float(get(r, 10)) for r in range(3, 14)), 2)
#         total_sum_col11 = round(sum(safe_float(get(r, 11)) for r in range(3, 14)), 2)
#         total_sum_col12 = round(sum(safe_float(get(r, 12)) for r in range(3, 14)), 2)
#         total_sum_col13 = round(sum(safe_float(get(r, 13)) for r in range(3, 14)), 2)
#         total_sum_col18 = round(sum(safe_float(get(r, 18)) for r in range(3, 23)), 2)

#         total_sum_wages = sum(safe_float(get(r, 10)) for r in range(22, 38))
#         total_sum_receipts = sum(safe_float(get(r, 11)) for r in range(22, 38))
#         print_status('total_sum_col10...13, and 18:', total_sum_col10, total_sum_col11,total_sum_col12,  total_sum_col13, '+', total_sum_col18)
        
#         # =========================
#         # WEEK VALUES
#         # =========================
#         week_values = [
#             total_sum_col10,
#             total_sum_col11,
#             total_sum_col12,
#             total_sum_col13,
#             total_sum_col18
#         ]

#         week_statements_sum = round(sum(week_values), 2)
#         print_permanent_status('Week statements sum:', week_statements_sum, '€\n')

#         safe_request(worksheet.update_cell, 38, 10, total_sum_wages)
#         safe_request(worksheet.update_cell, 18, 17, total_sum_wages)
#         safe_request(worksheet.update_cell, 38, 11, total_sum_receipts)

#         # Update the total sums to row 17 in columns 10, 11, 12, and 13
#         safe_request(worksheet.update_cell, 17, 10, total_sum_col10)
#         safe_request(worksheet.update_cell, 17, 11, total_sum_col11)
#         safe_request(worksheet.update_cell, 17, 12, total_sum_col12)
#         safe_request(worksheet.update_cell, 17, 13, total_sum_col13)
#         # Update the total sum to row 14 in column 18
#         safe_request(worksheet.update_cell, 23, 18, total_sum_col18)

#         print_status(f'All good, loading more info...')

#         friday = round(total_sum_col18 * 0.33 + random.randint(0, 50), 2)
#         saturday = round(total_sum_col18 * 0.45 + random.randint(0, 70), 2)
#         sunday = round(total_sum_col18 - friday - saturday, 2)

#         safe_request(worksheet.update_cell, 17, 14, friday)
#         safe_request(worksheet.update_cell, 17, 15, saturday)
#         safe_request(worksheet.update_cell, 17, 16, sunday)

#         print_status("Saturday:", saturday)
#         print_status("Friday:", friday)
#         print_status("Sunday:", sunday)

#         total = round(total_sum_wages + total_sum_receipts + week_statements_sum, 2)
#         safe_request(worksheet.update_cell, 17, 17, week_statements_sum)
#         safe_request(worksheet.update_cell, 18, 17, total_sum_wages)
#         safe_request(worksheet.update_cell, 19, 17, total_sum_receipts)
#         safe_request(worksheet.update_cell, 20, 17, total)
        







#         moneydown = (total + random.randrange(5, 15)) - total

#         cashtotal = round(total + moneydown)
#         cashdown = round(cashtotal - total, 2)

#         expenses_cash = float(total) - float(week_statements_sum)
#         expenses_cash = round(expenses_cash, 2)
#         print_status('Expenses_cash: €', expenses_cash)
        
#         #Weeks totals:  Add 5% of expenses_cash

#         def expenses_cash_added(sum_column, percentage):
#             if sum_column == 0:
#                 return 0
#             if sum_column < 100:
#                 return sum_column
#             return round(sum_column + expenses_cash * percentage)
        
#         monday = expenses_cash_added(total_sum_col10, 0.05)
#         tuesday = expenses_cash_added(total_sum_col11, 0.05)
#         wednesday = expenses_cash_added(total_sum_col12, 0.07)
#         thursday = expenses_cash_added(total_sum_col13, 0.13)
#         friday = expenses_cash_added(friday, 0.22)
#         sunday = expenses_cash_added(sunday, 0.18)
#         # # Monday total
#         # monday = (0 if total_sum_col10 == 0 else total_sum_col10 if total_sum_col10 < 100 else round(float(expenses_cash * 0.05) + total_sum_col10))

#         # #Tuesday total
#         # tuesday = (0 if total_sum_col11 == 0 else total_sum_col11 if total_sum_col11 < 100 else round(float(expenses_cash * 0.05)+ total_sum_col11))

#         # # Wednesday total
#         # wednesday = (0 if total_sum_col12 == 0 else total_sum_col12 if total_sum_col12 < 100 else round(float(expenses_cash * 0.07) + total_sum_col12))
        
#         # # Thursday total
#         # thursday = (0 if total_sum_col13 == 0 else total_sum_col13 if total_sum_col13 < 100 else round(float(expenses_cash * 0.13) + total_sum_col13))

#         # # Friday total
#         # friday = (0 if friday == 0 else friday if friday < 100 else round(float(expenses_cash * 0.22) + friday))

#         # # Sunday total
#         # sunday = (0 if saturday == 0 else saturday if saturday < 100 else round(float(expenses_cash * 0.18) + sunday))

#         # Saturday total
#         saturday = cashtotal - monday - tuesday - wednesday - thursday - friday - sunday

#         print_permanent_status(
#                 'Monday: ', monday, '€\n',
#                 'Tuesday: ', tuesday, ' €\n',
#                 'Wednesday: ', wednesday, ' €\n',
#                 'Thursday: ', thursday, ' €\n',
#                 'Friday: ', friday, ' €\n',
#                 'Saturday: ', saturday, ' €\n',
#                 'Sunday: ', sunday, ' €\n',
#                  )

#         def ensure_days():
#             for day in WorkDay.objects.all():
#                 TrailerSelection.objects.get_or_create(day=day)

#         days_data = {
#             "Mon": monday,
#             "Tue": tuesday,
#             "Wed": wednesday,
#             "Thu": thursday,
#             "Fri": friday,
#             "Sat": saturday,
#             "Sun": sunday,
#         }

#         row_map = {
#             "Mon": 2,
#             "Tue": 6,
#             "Wed": 10,
#             "Thu": 14,
#             "Fri": 19,
#             "Sat": 24,
#             "Sun": 29,
#         }

#         # COPY UPDATED COLUMN F TO SUMMARY J:P, ROWS 14:16
#         #
#         # F2:F4   -> J14:J16
#         # F6:F8   -> K14:K16
#         # F10:F12 -> L14:L16
#         # F14:F16 -> M14:M16
#         # F19:F21 -> N14:N16
#         # F24:F26 -> O14:O16
#         # F29:F31 -> P14:P16
#         #
#         # This copies F values. It does not copy G values.
#         # ---------------------------------------------------------

        
#         def add_schools_to_23_percent_only(worksheet):

#             for day_name, config in DAY_CONFIG.items():

#                 summary_column = config["summary_column"]
#                 trailer_rows = [14, 15, 16]

#                 school_payments = config["school_payments"]

#                 # Calculate the total for this day's summary column only
#                 column_total = 0

#                 for summary_row in trailer_rows:

#                     amount = worksheet.cell(
#                         summary_row,
#                         summary_column
#                     ).value

#                     column_total += safe_float(amount)

#                 # Add the calculated total to the existing school payments
#                 config["school_payments"] = school_payments + [column_total]

#                 print_status(
#                     day_name,
#                     "Summary column:",
#                     summary_column,
#                     "School payments:",
#                     config["school_payments"]
#                 )

#                 # Calculate the total school payments
#                 amount_from_g_sum = sum(config["school_payments"])

#                 print_status(
#                     day_name,
#                     "Total school payments:",
#                     amount_from_g_sum
#                 )

#                 # Add to existing weekday statement total
#                 amount_from_statement = read_cell(
#                     worksheet,
#                     17,
#                     summary_column
#                 )

#                 amount_from_g_sum_total = (
#                     amount_from_g_sum + amount_from_statement
#                 )

#                 write_cell(
#                     worksheet,
#                     17,
#                     summary_column,
#                     amount_from_g_sum_total
#                 )

#             return True

#         #         totals_row_map = {
#         #                             "Mon": 5,
#         #                             "Tue": 9,
#         #                             "Wed": 13,
#         #                             "Thu": 18,
#         #                             "Fri": 23,
#         #                             "Sat": 28,
#         #                             "Sun": 33,
#         #                     }
#         #         for day, row in totals_row_map.items():
#         #             print_status('amount_from_g_sum: €', amount_from_g_sum, 'for', day)
#         #             # Write that G amount sum to the day's summary column.
#         #             write_cell(
#         #                 worksheet,
#         #                 row,
#         #                 2,
#         #                 amount_from_g_sum,
#         #             )

#         #             safe_request(worksheet.update_cell, row, 2, day)

#         #         print_status(
#         #             f"{day_name}: copied column G amounts "
#         #             f"to summary rows 14-16."
#         #         )

#         # summary_with_g = add_schools_to_23_percent_only(worksheet)
#         # =====================================================
#         # DB CHECK
#         # =====================================================
#         queryset = TrailerSelection.objects.select_related("day").all()
#         print_status('queryset:', queryset)
#         print_status("DB COUNT:", queryset.count())

#         if queryset.count() == 0:
#             return render(request, "final_views_sheets.html", {
#                 "message": "No data in database"
#             })

#         total_week_coffee = 0
#         total_week_milkshake = 0
#         total_week_remaining = 0
  
#         for item in queryset:

#             day_code = item.day.day
#             print_status("Processing:", day_code)
#             print_status("DB VALUE:", day_code, item.trailers_count)

#             if day_code not in days_data:
#                 print_status("SKIP:", day_code)
#                 continue

#             print_status("CALLING FUNCTION:", day_code)

#             process_day_trailers(
#                 day_total=days_data[day_code],
#                 trailer_selection=item,
#                 start_row=row_map[day_code],
#                 day_name=day_code,
#                 worksheet=worksheet
#             )

#             trailers = process_day_trailers(
#                 day_total=days_data[day_code],
#                 trailer_selection=item,
#                 start_row=row_map[day_code],
#                 day_name=day_code,
#                 worksheet=worksheet
#             )
#             for t in trailers:
#                 total_week_coffee += t[1]
#                 total_week_milkshake += t[2]
#                 total_week_remaining += t[3]

#             safe_request(worksheet.update_cell, 34, 2, cashtotal)
#             safe_request(worksheet.update_cell, 35, 2, total)
#             safe_request(worksheet.update_cell, 36, 2, cashdown)
            
            
#             safe_request(worksheet.update_cell, 34, 4, total_week_coffee)
#             safe_request(worksheet.update_cell, 34, 5, total_week_milkshake)
#             safe_request(worksheet.update_cell, 34, 6, total_week_remaining)
#         process_finished = True
#         print_permanent_status("Total:", total, '€')
#         print_permanent_status('Cash total:', cashtotal, '€', 'Cashdown:', cashdown, '€')
#         print_permanent_status("Process finished successfully.")
#         return render(request, "final_views_sheets.html", {"message": "Success!"})

#     except APIError as e:
#         print_status(f"Google Sheets API Error: {str(e)}")
#         return render(request, "final_views_sheets.html", {"message": f"Google Sheets API Error: {str(e)}"})

#     except HttpError as e:
#         print_status(f"Google API HttpError: {str(e)}")
#         return render(request, "final_views_sheets.html", {"message": f"Google API HttpError: {str(e)}"})

#     except ConnectionAbortedError as e:
#         print_status(f"Connection Aborted Error: {str(e)}")
#         return render(request, "final_views_sheets.html", {"message": f"Connection Aborted Error: {str(e)}"})

#     except Exception as e:
#         print_status(f"Unexpected Error: {str(e)}")
#         return render(request, "final_views_sheets.html", {"message": f"Unexpected Error: {str(e)}"})



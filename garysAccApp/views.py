from django.shortcuts import render, redirect
from .models import TrailerSelection, WorkDay
from django.db import transaction
from django.contrib import messages
from django.utils.safestring import mark_safe
import time
import fitz  # PyMuPDF for PDF processing
import os
from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from .views_sheetprint import views_sheetprint 



# Step 1: Select number of trailers
def trailer_selection(request):
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    # Step 1: Ask for the number of trailers
    if request.method == "POST":
        trailer_counts = {day: int(request.POST.get(f"trailers_{day}", 0)) for day in days}
        request.session["trailer_counts"] = trailer_counts  # Store in session
        request.session.modified = True
        return redirect("trailer_step2")  # Refresh for Step 2

    return render(request, "trailer_selection.html", {
        "days": days,
        "trailer_counts": request.session.get("trailer_counts", {}),
    })


# Step 2: Enter Coffee & Milkshake Percentages
def trailer_step2(request):
    trailer_counts = request.session.get("trailer_counts", {})

    if "reset" in request.GET:
        request.session.flush()  # Clears ALL session data
        return redirect("trailer_selection")  # Redirect to Step 1

    if not trailer_counts:
        message = mark_safe("<script>setTimeout(() => { window.location.href='/trailer-selection/'; }, 3000);</script>")
        return render(request, "trailer_step2.html", {
            "trailer_counts": {},
            "step_completed": False,
            "message": message  # Pass JavaScript redirect
        })

    if request.method == "POST":
        coffee_data = {}
        milkshake_data = {}

        for day, count in trailer_counts.items():
            coffee_data[day] = []
            milkshake_data[day] = []
            
            for i in range(1, count + 1):
                coffee = request.POST.get(f"coffee_{day}_{i}", "0")
                milkshake = request.POST.get(f"milkshake_{day}_{i}", "0")
                coffee_data[day].append(float(coffee))
                milkshake_data[day].append(float(milkshake))

        request.session["coffee_data"] = coffee_data
        request.session["milkshake_data"] = milkshake_data
        return redirect("trailer_summary")

    return render(request, "trailer_step2.html", {
        "trailer_counts": trailer_counts,
        "step_completed": True,
        "message": ""
    })

def trailer_summary(request):
    workdays = WorkDay.objects.all()

    # Retrieve session data
    trailer_counts = request.session.get("trailer_counts", {})
    coffee_data = request.session.get("coffee_data", {})
    milkshake_data = request.session.get("milkshake_data", {})

    if "reset" in request.GET:
        request.session.pop("trailer_counts", None)
        request.session.pop("coffee_data", None)
        request.session.pop("milkshake_data", None)
        request.session.modified = True  # Ensure session updates
        return redirect("trailer_selection")  # Redirect back to Step 1

    print("SESSION trailer_counts:", trailer_counts)
    print("SESSION coffee_data:", coffee_data)
    print("SESSION milkshake_data:", milkshake_data)
    try:
        with transaction.atomic():

            for workday in workdays:
                day_name = workday.get_day_display()  # Monday

                trailers_count = trailer_counts.get(day_name, 0)
                coffee_list = coffee_data.get(day_name, [])
                milkshake_list = milkshake_data.get(day_name, [])

                coffee_percentage = (
                    sum(coffee_list) / len(coffee_list)
                    if coffee_list else 0
                )

                milkshake_percentage = (
                    sum(milkshake_list) / len(milkshake_list)
                    if milkshake_list else 0
                )

                obj, _ = TrailerSelection.objects.get_or_create(day=workday)

                obj.trailers_count = int(trailers_count)
                obj.coffee_percentage = float(coffee_percentage)
                obj.milkshake_percentage = float(milkshake_percentage)

                obj.save()

                print("SAVED:", day_name, trailers_count)

    except Exception as e:
        print("SAVE ERROR:", e)

    return render(request, "trailer_summary.html", {
        "workdays": workdays,
        "trailer_counts": trailer_counts,
        "coffee_data": coffee_data,
        "milkshake_data": milkshake_data,
    })


from django.urls import path
from .views import trailer_selection, trailer_step2, trailer_summary
from .views_sheetprint import views_sheetprint
from .final_views import final_views, process_final_views
from .final_views_sheets import final_views_sheets, process_final_views_sheets



urlpatterns = [
    path("", trailer_selection, name="trailer_selection"),
    path("trailer-selection/", trailer_selection, name="trailer_selection"),
    path("step2/", trailer_step2, name="trailer_step2"),
    path("summary/", trailer_summary, name="trailer_summary"),
    path("views_sheetprint/", views_sheetprint, name="views_sheetprint"),
    path("final_views/", final_views, name="final_views"),
    path("process_final_views/", process_final_views, name="process_final_views"),
    path("final_views_sheets/", final_views_sheets, name="final_views_sheets"),
    path("process_final_views_sheets/", process_final_views_sheets, name="process_final_views_sheets"),
]

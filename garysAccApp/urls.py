from django.urls import path
from .views import trailer_selection, trailer_step2, trailer_summary
from .views_sheetprint import views_sheetprint
from .final_views_sheets import final_views_sheets, process_final_views_sheets
from .final_views_sheets import get_status, clear_status


urlpatterns = [
    path("", trailer_selection, name="trailer_selection"),
    path("trailer-selection/", trailer_selection, name="trailer_selection"),
    path("step2/", trailer_step2, name="trailer_step2"),
    path("summary/", trailer_summary, name="trailer_summary"),
    path("views_sheetprint/", views_sheetprint, name="views_sheetprint"),
    path("final_views_sheets/", final_views_sheets, name="final_views_sheets"),
    path("process_final_views_sheets/", process_final_views_sheets, name="process_final_views_sheets"),
    path("get-status/", get_status, name="get_status"),
    path("clear-status/", clear_status, name="clear_status"),
]

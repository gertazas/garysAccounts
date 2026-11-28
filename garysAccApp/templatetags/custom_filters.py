from django import template
import random

register = template.Library()

@register.filter
def times(number):
    """Returns a range object for iteration in templates."""
    try:
        return range(int(number))
    except (TypeError, ValueError):
        return []

@register.filter
def get_item(dictionary, key):
    """Gets an item from a dictionary using a key."""
    return dictionary.get(key, "")

@register.filter
def get_item_dict(dictionary, key):
    """Retrieve a dictionary item by key, safely handling non-dict values."""
    if isinstance(dictionary, dict):
        return dictionary.get(key, {})
    return {}  # Return an empty dictionary if the input is not a dictionary

@register.filter
def subtract(value, arg):
    """Subtract arg from value, handling None values."""
    try:
        return float(value) - float(arg) if value and arg else float(value or 0)
    except (TypeError, ValueError):
        return 0  # Fallback to 0 if there's an issue

@register.filter
def get_index(lst, idx):
    """Returns the element at index `idx` from list `lst`."""
    try:
        return lst[int(idx)]
    except (IndexError, ValueError, TypeError):
        return ""

@register.filter
# Function to get a random number between 0 and 70
def get_random_number_70():
    return random.randint(0, 70)

@register.filter
# Function to get a random number between 0 and 12
def get_random_number_12():
    return random.randint(0, 12)

@register.filter
# Function to get a random number between 0 and 50
def get_random_number_50():
    return random.randint(0, 50)

@register.filter
def round_to_nearest_5(n):
    return round(n / 5) * 5

from django import template
from django.template.defaultfilters import stringfilter

# This is the registration object Django uses to find filters
register = template.Library()

@register.filter
def add_error_class(field, css_class='is-invalid'):
    if field.errors:
        # Return the field's widget with the added class
        return field.as_widget(attrs={'class': css_class})
    
    # If no errors, return the field widget as is
    return field.as_widget()

@register.filter
def add_control_class(field, css_class):
    """
    Adds a CSS class to a Django form field's widget.
    This is useful for applying standard form styling classes (e.g., 'form-control').

    Usage: {{ form.my_field|add_control_class:'form-control' }}
    """
    return field.as_widget(attrs={'class': css_class})

@register.filter
def add_placeholder(field, placeholder_text):
    """
    Adds a placeholder attribute to a form field.
    """
    return field.as_widget(attrs={'placeholder': placeholder_text})

@register.filter
@stringfilter
def split_by_newline(value):
    """
    Splits a string by newline characters ('\n'), strips leading/trailing
    whitespace from each line, and filters out empty lines.
    
    This replaces the need for the non-existent '|trim' filter in the template.
    """
    # 1. Split the string by newline
    lines = value.split('\n')

    # 2. Strip whitespace from each line and filter out empty/whitespace-only strings
    cleaned_lines = [line.strip() for line in lines if line.strip()]

    return cleaned_lines
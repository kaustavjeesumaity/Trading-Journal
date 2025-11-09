"""Template filters for analytics"""
import json
from django import template

register = template.Library()

@register.filter(name='jsonify')
def jsonify(data):
    """Convert Python data to JSON for JavaScript"""
    return json.dumps(data)

"""
Utils package for Socrates AI Learning Assistant
"""

from .router import route_query, explain_routing
from .guardrails import apply_guardrails, check_forbidden_topics, check_prompt_injection

__all__ = [
    'route_query',
    'explain_routing',
    'apply_guardrails',
    'check_forbidden_topics',
    'check_prompt_injection'
]













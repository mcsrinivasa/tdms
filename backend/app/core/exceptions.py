"""Custom domain exceptions."""
from __future__ import annotations


class DomainError(Exception):
    """Base domain exception."""


class NotFoundError(DomainError):
    def __init__(self, resource: str, identifier: str):
        super().__init__(f"{resource} '{identifier}' not found")
        self.resource = resource
        self.identifier = identifier


class ValidationError(DomainError):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message

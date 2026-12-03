"""Reexport del modelo destino (compatibilidad con mock IntegrationMapper)."""

from app.integration.target_schema import TransactionIn

__all__ = ["TransactionIn"]
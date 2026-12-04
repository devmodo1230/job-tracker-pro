"""Pydantic schemas: the shapes of API request and response bodies.

Keep them separate from the models so the API can change without changing
the database, e.g. ApplicationCreate, ApplicationUpdate, ApplicationRead.
"""

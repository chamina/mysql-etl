from dataclasses import dataclass


@dataclass
class Person:
    """Domain model for Person data"""
    id: str
    name: str
    language: str
    bio: str
    version: str

from datetime import datetime as DateTime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class Category(str, Enum):
    guest = "guest"
    pool = "pool"
    pet_walk = "pet_walk"
    cleaning = "cleaning"
    transport = "transport"
    delivery = "delivery"
    repair = "repair"
    other = "other"


class TimeRange(str, Enum):
    morning = "morning"
    afternoon = "afternoon"
    evening = "evening"
    night = "night"


class Priority(str, Enum):
    low = "low"
    normal = "normal"
    high = "high"
    urgent = "urgent"


class Confidence(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class Recurrence(str, Enum):
    none = "none"
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"


class Task(BaseModel):
    title: str
    description: str
    category: Category
    datetime: Optional[DateTime] = None
    time_range: Optional[TimeRange] = None
    duration_minutes: Optional[int] = None
    recurrence: Recurrence = Recurrence.none
    location: Optional[str] = None
    participants: List[str] = Field(default_factory=list)
    priority: Priority = Priority.normal
    source_fragment: str
    confidence: Confidence
    needs_clarification: bool
    clarification_questions: List[str] = Field(default_factory=list)


class Breakdown(BaseModel):
    tasks: List[Task]
    unclear_items: List[str] = Field(default_factory=list)
    ignored_context: Optional[str] = None

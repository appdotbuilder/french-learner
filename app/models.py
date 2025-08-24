from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from decimal import Decimal


# Enums for exercise types and difficulty levels
class ExerciseType(str, Enum):
    MULTIPLE_CHOICE = "multiple_choice"
    FILL_IN_BLANK = "fill_in_blank"
    MATCHING = "matching"
    TRANSLATION = "translation"
    LISTENING = "listening"
    SPEAKING = "speaking"


class DifficultyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class QuestionType(str, Enum):
    TEXT = "text"
    AUDIO = "audio"
    IMAGE = "image"


class ProgressStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    MASTERED = "mastered"


# User model
class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(max_length=50, unique=True)
    email: str = Field(max_length=255, unique=True, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    is_active: bool = Field(default=True)
    total_xp: int = Field(default=0)
    streak_days: int = Field(default=0)
    longest_streak: int = Field(default=0)
    last_activity_date: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    progress_records: List["UserProgress"] = Relationship(back_populates="user")
    exercise_attempts: List["ExerciseAttempt"] = Relationship(back_populates="user")
    achievements: List["UserAchievement"] = Relationship(back_populates="user")


# Language model
class Language(SQLModel, table=True):
    __tablename__ = "languages"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100, unique=True)
    code: str = Field(max_length=5, unique=True)  # e.g., 'fr' for French
    flag_emoji: str = Field(max_length=10, default="🇫🇷")
    is_active: bool = Field(default=True)

    # Relationships
    courses: List["Course"] = Relationship(back_populates="language")


# Course model (equivalent to Duolingo's skill tree)
class Course(SQLModel, table=True):
    __tablename__ = "courses"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    description: str = Field(max_length=1000, default="")
    language_id: int = Field(foreign_key="languages.id")
    difficulty_level: DifficultyLevel = Field(default=DifficultyLevel.BEGINNER)
    order_index: int = Field(default=0)
    is_active: bool = Field(default=True)
    xp_reward: int = Field(default=10)

    # Relationships
    language: Language = Relationship(back_populates="courses")
    lessons: List["Lesson"] = Relationship(back_populates="course")
    progress_records: List["UserProgress"] = Relationship(back_populates="course")


# Lesson model
class Lesson(SQLModel, table=True):
    __tablename__ = "lessons"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    description: str = Field(max_length=1000, default="")
    course_id: int = Field(foreign_key="courses.id")
    order_index: int = Field(default=0)
    is_active: bool = Field(default=True)
    xp_reward: int = Field(default=5)

    # Relationships
    course: Course = Relationship(back_populates="lessons")
    exercises: List["Exercise"] = Relationship(back_populates="lesson")


# Exercise model
class Exercise(SQLModel, table=True):
    __tablename__ = "exercises"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    lesson_id: int = Field(foreign_key="lessons.id")
    exercise_type: ExerciseType
    question_text: str = Field(max_length=1000)
    question_type: QuestionType = Field(default=QuestionType.TEXT)
    question_audio_url: Optional[str] = Field(default=None, max_length=500)
    question_image_url: Optional[str] = Field(default=None, max_length=500)
    correct_answer: str = Field(max_length=500)
    explanation: Optional[str] = Field(default=None, max_length=1000)
    difficulty_level: DifficultyLevel = Field(default=DifficultyLevel.BEGINNER)
    order_index: int = Field(default=0)
    is_active: bool = Field(default=True)

    # JSON field for exercise-specific data (options, matching pairs, etc.)
    exercise_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))

    # Relationships
    lesson: Lesson = Relationship(back_populates="exercises")
    attempts: List["ExerciseAttempt"] = Relationship(back_populates="exercise")


# Exercise attempt tracking
class ExerciseAttempt(SQLModel, table=True):
    __tablename__ = "exercise_attempts"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    exercise_id: int = Field(foreign_key="exercises.id")
    user_answer: str = Field(max_length=1000)
    is_correct: bool
    time_taken_seconds: Optional[int] = Field(default=None)
    hint_used: bool = Field(default=False)
    attempts_count: int = Field(default=1)
    xp_earned: int = Field(default=0)
    attempted_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="exercise_attempts")
    exercise: Exercise = Relationship(back_populates="attempts")


# User progress tracking
class UserProgress(SQLModel, table=True):
    __tablename__ = "user_progress"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    course_id: int = Field(foreign_key="courses.id")
    status: ProgressStatus = Field(default=ProgressStatus.NOT_STARTED)
    completion_percentage: Decimal = Field(default=Decimal("0"), max_digits=5, decimal_places=2)
    total_exercises: int = Field(default=0)
    completed_exercises: int = Field(default=0)
    correct_answers: int = Field(default=0)
    total_attempts: int = Field(default=0)
    xp_earned: int = Field(default=0)
    started_at: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    last_accessed_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="progress_records")
    course: Course = Relationship(back_populates="progress_records")


# Achievement system
class Achievement(SQLModel, table=True):
    __tablename__ = "achievements"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=200)
    description: str = Field(max_length=1000)
    icon: str = Field(max_length=100)  # emoji or icon identifier
    category: str = Field(max_length=100)  # e.g., "streak", "completion", "accuracy"
    requirement_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    xp_reward: int = Field(default=0)
    is_active: bool = Field(default=True)

    # Relationships
    user_achievements: List["UserAchievement"] = Relationship(back_populates="achievement")


# User achievements junction table
class UserAchievement(SQLModel, table=True):
    __tablename__ = "user_achievements"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    achievement_id: int = Field(foreign_key="achievements.id")
    earned_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="achievements")
    achievement: Achievement = Relationship(back_populates="user_achievements")


# Study session tracking for analytics
class StudySession(SQLModel, table=True):
    __tablename__ = "study_sessions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    language_id: int = Field(foreign_key="languages.id")
    started_at: datetime = Field(default_factory=datetime.utcnow)
    ended_at: Optional[datetime] = Field(default=None)
    duration_seconds: Optional[int] = Field(default=None)
    exercises_completed: int = Field(default=0)
    correct_answers: int = Field(default=0)
    xp_earned: int = Field(default=0)


# Non-persistent schemas for validation and API
class UserCreate(SQLModel, table=False):
    username: str = Field(max_length=50)
    email: str = Field(max_length=255)
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)


class UserUpdate(SQLModel, table=False):
    first_name: Optional[str] = Field(default=None, max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)


class ExerciseCreate(SQLModel, table=False):
    lesson_id: int
    exercise_type: ExerciseType
    question_text: str = Field(max_length=1000)
    question_type: QuestionType = Field(default=QuestionType.TEXT)
    question_audio_url: Optional[str] = Field(default=None, max_length=500)
    question_image_url: Optional[str] = Field(default=None, max_length=500)
    correct_answer: str = Field(max_length=500)
    explanation: Optional[str] = Field(default=None, max_length=1000)
    difficulty_level: DifficultyLevel = Field(default=DifficultyLevel.BEGINNER)
    exercise_data: Dict[str, Any] = Field(default={})


class ExerciseAttemptCreate(SQLModel, table=False):
    exercise_id: int
    user_answer: str = Field(max_length=1000)
    time_taken_seconds: Optional[int] = Field(default=None)
    hint_used: bool = Field(default=False)


class ProgressUpdate(SQLModel, table=False):
    status: Optional[ProgressStatus] = Field(default=None)
    completion_percentage: Optional[Decimal] = Field(default=None, max_digits=5, decimal_places=2)
    completed_exercises: Optional[int] = Field(default=None)
    correct_answers: Optional[int] = Field(default=None)


class CourseCreate(SQLModel, table=False):
    title: str = Field(max_length=200)
    description: str = Field(max_length=1000, default="")
    language_id: int
    difficulty_level: DifficultyLevel = Field(default=DifficultyLevel.BEGINNER)
    xp_reward: int = Field(default=10)


class LessonCreate(SQLModel, table=False):
    title: str = Field(max_length=200)
    description: str = Field(max_length=1000, default="")
    course_id: int
    xp_reward: int = Field(default=5)

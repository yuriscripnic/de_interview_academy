from pydantic import BaseModel


class ProfileOut(BaseModel):
    total_xp: int
    level: int
    xp_into_level: int
    xp_for_next: int
    current_streak: int
    longest_streak: int
    solved_count: int
    mastered_count: int

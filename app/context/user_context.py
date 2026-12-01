from dataclasses import dataclass, field

@dataclass
class UserSchema:
    user_name: str
    user_id: int
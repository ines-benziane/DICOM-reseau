from dataclasses import dataclass 
from typing import Optional, List

@dataclass(frozen=True)
class Study:
    """Study entity"""
    study_instatnce_uid: str
    study_description: Optional[str] = None
    patient_id: Optional[str] = None
    study_date: Optional[str] = None

    def __post_init__(self):
        if not self.study_instance_uid:
            raise ValueError("study_instance_uid can't be empty")

"""Donor data model."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Donor:
    """献血者数据模型。

    Attributes:
        donor_id: 献血者编号
        name: 姓名
        abo: ABO血型
        rh: Rh血型（阳/阴）
        collected_at: 最近一次献血时间
        blood_type_code: 血型代码（如 A+, AB- 等）
    """

    donor_id: str
    name: str
    abo: str  # A/B/AB/O
    rh: str   # +/-
    collected_at: datetime
    blood_type_code: str  # e.g., "A+", "AB-"

    def to_dict(self) -> dict:
        """转换为字典格式。"""
        return {
            "donor_id": self.donor_id,
            "name": self.name,
            "abo": self.abo,
            "rh": self.rh,
            "collected_at": self.collected_at.isoformat(),
            "blood_type_code": self.blood_type_code,
        }
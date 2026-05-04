"""Patient data model."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Patient:
    """患者数据模型。

    Attributes:
        patient_id: 患者编号
        name: 姓名
        bed_no: 床位号
        dept: 科室
        abo: ABO血型
        rh: Rh血型（阳/阴）
    """

    patient_id: str
    name: str
    abo: str  # A/B/AB/O
    rh: str   # +/-
    bed_no: Optional[str] = None
    dept: Optional[str] = None

    def to_dict(self) -> dict:
        """转换为字典格式。"""
        return {
            "patient_id": self.patient_id,
            "name": self.name,
            "bed_no": self.bed_no,
            "dept": self.dept,
            "abo": self.abo,
            "rh": self.rh,
        }
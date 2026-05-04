"""Blood type enumeration."""
from enum import Enum


class BloodType(Enum):
    """血型枚举（ABO × Rh 组合）。

    血型系统组合：
    - ABO血型：A、B、AB、O
    - Rh血型：阳性(+)、阴性(-)

    常见组合：A+, A-, B+, B-, AB+, AB-, O+, O-
    """

    # ABO × Rh 组合
    A_POSITIVE = "A+"
    A_NEGATIVE = "A-"
    B_POSITIVE = "B+"
    B_NEGATIVE = "B-"
    AB_POSITIVE = "AB+"
    AB_NEGATIVE = "AB-"
    O_POSITIVE = "O+"
    O_NEGATIVE = "O-"

    @classmethod
    def from_abo_rh(cls, abo: str, rh: str) -> "BloodType":
        """从ABO和Rh构建血型枚举值。"""
        abo = abo.upper()
        rh = rh.strip()
        sign = "+" if rh in ["+", "positive", "阳"] else "-"
        key = f"{abo}_{'POSITIVE' if sign == '+' else 'NEGATIVE'}"
        return cls[key]

    @classmethod
    def all_types(cls) -> list:
        """返回所有血型列表。"""
        return [cls.A_POSITIVE, cls.A_NEGATIVE, cls.B_POSITIVE, cls.B_NEGATIVE,
                cls.AB_POSITIVE, cls.AB_NEGATIVE, cls.O_POSITIVE, cls.O_NEGATIVE]

    @classmethod
    def compatible_types(cls, blood_type: "BloodType") -> list:
        """返回与给定血型兼容的血型列表（用于配血参考）。"""
        # 简化版配型规则：
        # O- 可以给所有人
        # O+ 可以给 O+, A+, B+, AB+
        # A- 可以给 A-, A+, AB-, AB+
        # A+ 可以给 A+, AB+
        # B- 可以给 B-, B+, AB-, AB+
        # B+ 可以给 B+, AB+
        # AB- 可以给 AB-, AB+
        # AB+ 可以给 AB+

        compat = {
            cls.O_NEGATIVE: cls.all_types(),
            cls.O_POSITIVE: [cls.O_POSITIVE, cls.A_POSITIVE, cls.B_POSITIVE, cls.AB_POSITIVE],
            cls.A_NEGATIVE: [cls.A_NEGATIVE, cls.A_POSITIVE, cls.AB_NEGATIVE, cls.AB_POSITIVE],
            cls.A_POSITIVE: [cls.A_POSITIVE, cls.AB_POSITIVE],
            cls.B_NEGATIVE: [cls.B_NEGATIVE, cls.B_POSITIVE, cls.AB_NEGATIVE, cls.AB_POSITIVE],
            cls.B_POSITIVE: [cls.B_POSITIVE, cls.AB_POSITIVE],
            cls.AB_NEGATIVE: [cls.AB_NEGATIVE, cls.AB_POSITIVE],
            cls.AB_POSITIVE: [cls.AB_POSITIVE],
        }
        return compat.get(blood_type, [])

    def is_rh_negative(self) -> bool:
        """是否为Rh阴性。"""
        return self.value.endswith("-")

    def is_ab(self) -> bool:
        """是否为AB型（万能受血者）。"""
        return self.value.startswith("AB")

    def is_o(self) -> bool:
        """是否为O型（万能供血者）。"""
        return self.value.startswith("O")
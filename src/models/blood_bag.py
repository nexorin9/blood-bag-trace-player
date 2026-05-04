"""Blood bag data model."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class BloodBag:
    """血袋数据模型。

    Attributes:
        bag_id: 血袋编号
        donor_id: 献血者编号
        abo: ABO血型
        rh: Rh血型（阳/阴）
        collected_at: 采集时间
        expires_at: 失效时间
        storage_unit: 储存单元编号
        status: 当前状态
    """

    bag_id: str
    donor_id: str
    abo: str  # A/B/AB/O
    rh: str   # +/-
    collected_at: datetime
    expires_at: datetime
    storage_unit: str
    status: str  # collected, stored, in_transit, transfused, expired, discarded

    def is_expired(self, at_time: Optional[datetime] = None) -> bool:
        """检查血袋是否已过期。"""
        check_time = at_time or datetime.now()
        return check_time > self.expires_at

    def age_days(self, at_time: Optional[datetime] = None) -> float:
        """计算血袋年龄（天）。"""
        check_time = at_time or datetime.now()
        delta = check_time - self.collected_at
        return delta.total_seconds() / 86400

    def to_dict(self) -> dict:
        """转换为字典格式（用于序列化）。"""
        return {
            "bag_id": self.bag_id,
            "donor_id": self.donor_id,
            "abo": self.abo,
            "rh": self.rh,
            "collected_at": self.collected_at.isoformat(),
            "expires_at": self.expires_at.isoformat(),
            "storage_unit": self.storage_unit,
            "status": self.status,
        }
"""Storage unit data model."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class StorageUnit:
    """储存单元数据模型。

    Attributes:
        unit_id: 储存单元编号（如血库冰箱编号）
        temperature: 当前温度（摄氏度）
        in_time: 入库时间
        out_time: 出库时间（如未出库则为 None）
        bag_id: 血袋编号（仅在库时有意义）
    """

    unit_id: str
    temperature: float  # 摄氏度
    in_time: datetime
    out_time: Optional[datetime] = None
    bag_id: Optional[str] = None

    def is_in_storage(self) -> bool:
        """是否在库中。"""
        return self.out_time is None and self.bag_id is not None

    def storage_duration_minutes(self, at_time: Optional[datetime] = None) -> float:
        """计算在库时长（分钟）。"""
        check_time = at_time or datetime.now()
        end = self.out_time or check_time
        delta = end - self.in_time
        return delta.total_seconds() / 60

    def to_dict(self) -> dict:
        """转换为字典格式。"""
        return {
            "unit_id": self.unit_id,
            "temperature": self.temperature,
            "in_time": self.in_time.isoformat(),
            "out_time": self.out_time.isoformat() if self.out_time else None,
            "bag_id": self.bag_id,
        }
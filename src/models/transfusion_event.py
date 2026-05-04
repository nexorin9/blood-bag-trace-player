"""Transfusion event data model."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class TransfusionEvent:
    """输血事件数据模型。

    Attributes:
        event_id: 事件编号
        bag_id: 血袋编号
        patient_id: 患者编号
        start_time: 开始输血时间
        end_time: 结束输血时间
        flow_rate: 输血速率（滴/分钟或ml/小时）
        reaction_record: 输血反应记录（如无反应则为 None）
        nurse_id: 护士编号
    """

    event_id: str
    bag_id: str
    patient_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    flow_rate: Optional[str] = None  # e.g., "30滴/分" or "100ml/h"
    reaction_record: Optional[str] = None  # None 表示无反应
    nurse_id: Optional[str] = None

    def duration_minutes(self) -> Optional[float]:
        """计算输血持续时长（分钟）。"""
        if self.end_time is None:
            return None
        delta = self.end_time - self.start_time
        return delta.total_seconds() / 60

    def has_reaction(self) -> bool:
        """是否有输血反应记录。"""
        return self.reaction_record is not None and len(self.reaction_record) > 0

    def to_dict(self) -> dict:
        """转换为字典格式。"""
        return {
            "event_id": self.event_id,
            "bag_id": self.bag_id,
            "patient_id": self.patient_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "flow_rate": self.flow_rate,
            "reaction_record": self.reaction_record,
            "nurse_id": self.nurse_id,
        }
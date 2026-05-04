"""输血事件数据生成器。"""
import random
from datetime import datetime, timedelta
from typing import List, Optional

from models.transfusion_event import TransfusionEvent
from models.enums import ReactionSeverity
from simulator.base_simulator import BaseSimulator, get_default_simulator


class TransfusionEventGenerator:
    """输血事件数据生成器。

    Attributes:
        simulator: 基础模拟器实例
    """

    def __init__(self, simulator: Optional[BaseSimulator] = None):
        """初始化输血事件生成器。

        Args:
            simulator: 基础模拟器实例，默认全局实例
        """
        self.simulator = simulator or get_default_simulator()

    def generate(
        self,
        event_id: Optional[str] = None,
        bag_id: Optional[str] = None,
        patient_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        reaction_severity: Optional[str] = None,
        reaction_recorded: bool = False,
    ) -> TransfusionEvent:
        """生成单个输血事件。

        Args:
            event_id: 事件编号，默认自动生成
            bag_id: 血袋编号
            patient_id: 患者编号
            start_time: 输血开始时间，默认当前时间前推
            reaction_severity: 反应严重程度（无反应时为None）
            reaction_recorded: 是否已记录反应

        Returns:
            TransfusionEvent 对象
        """
        if event_id is None:
            event_id = self.simulator.generate_id("EVENT")

        if start_time is None:
            start_time = self.simulator.generate_past_date(days_ago=1, max_days_ago=60)

        # 输血时长 30分钟 - 4小时
        duration_minutes = random.randint(30, 240)
        end_time = start_time + timedelta(minutes=duration_minutes)

        # 滴速 20-60 滴/分钟
        flow_rate = random.randint(20, 60)

        # 护士姓名
        nurse_id = self.simulator.generate_name()

        # 反应记录
        reaction_record = ""
        if reaction_severity:
            reaction_record = self._generate_reaction_record(reaction_severity)

        return TransfusionEvent(
            event_id=event_id,
            bag_id=bag_id or self.simulator.generate_id("BAG"),
            patient_id=patient_id or self.simulator.generate_id("PATIENT"),
            start_time=start_time,
            end_time=end_time,
            flow_rate=flow_rate,
            reaction_record=reaction_record,
            nurse_id=nurse_id,
        )

    def _generate_reaction_record(self, severity: str) -> str:
        """生成反应记录文本。

        Args:
            severity: 严重程度

        Returns:
            反应记录文本
        """
        if severity == "无":
            return ""

        reaction_types = {
            "轻度": ["皮肤瘙痒", "轻度皮疹", "发热（体温升高1°C）"],
            "中度": ["寒战", "发热（体温升高2°C）", "恶心", "呕吐"],
            "重度": ["血压下降", "呼吸困难", "胸闷", "心悸"],
        }

        symptoms = reaction_types.get(severity, ["未知症状"])
        return random.choice(symptoms)

    def generate_with_reaction(
        self,
        event_id: Optional[str] = None,
        bag_id: Optional[str] = None,
        patient_id: Optional[str] = None,
        severity: str = "轻度",
    ) -> TransfusionEvent:
        """生成有输血反应的事件。

        Args:
            event_id: 事件编号
            bag_id: 血袋编号
            patient_id: 患者编号
            severity: 严重程度（轻度/中度/重度）

        Returns:
            有反应记录的 TransfusionEvent
        """
        return self.generate(
            event_id=event_id,
            bag_id=bag_id,
            patient_id=patient_id,
            reaction_severity=severity,
            reaction_recorded=True,
        )

    def generate_batch(
        self,
        count: int,
        bag_ids: Optional[List[str]] = None,
        patient_ids: Optional[List[str]] = None,
    ) -> List[TransfusionEvent]:
        """批量生成输血事件。

        Args:
            count: 生成数量
            bag_ids: 血袋编号列表，默认自动生成
            patient_ids: 患者编号列表，默认自动生成

        Returns:
            TransfusionEvent 对象列表
        """
        events = []
        for i in range(count):
            bag_id = bag_ids[i] if bag_ids and i < len(bag_ids) else None
            patient_id = patient_ids[i] if patient_ids and i < len(patient_ids) else None

            # 5%概率有反应
            has_reaction = random.random() < 0.05
            severity = random.choice(["轻度", "中度", "重度"]) if has_reaction else None

            if has_reaction:
                event = self.generate_with_reaction(
                    event_id=None,
                    bag_id=bag_id,
                    patient_id=patient_id,
                    severity=severity,
                )
            else:
                event = self.generate(
                    event_id=None,
                    bag_id=bag_id,
                    patient_id=patient_id,
                    reaction_severity=severity,
                )
            events.append(event)

        return events
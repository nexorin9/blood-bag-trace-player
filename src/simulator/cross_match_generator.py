"""配血记录数据生成器。"""
import random
from datetime import datetime, timedelta
from typing import List, Optional

from models.association import CrossMatchResult
from models.enums import CrossMatchStatus
from simulator.base_simulator import BaseSimulator, get_default_simulator


class CrossMatchGenerator:
    """配血记录数据生成器。

    Attributes:
        simulator: 基础模拟器实例
    """

    # 配血方式
    CROSS_MATCH_METHODS = [
        "盐水交叉配血",
        "凝聚胺交叉配血",
        "微柱凝胶交叉配血",
        "抗人球蛋白交叉配血",
    ]

    def __init__(self, simulator: Optional[BaseSimulator] = None):
        """初始化配血记录生成器。

        Args:
            simulator: 基础模拟器实例，默认全局实例
        """
        self.simulator = simulator or get_default_simulator()

    def generate(
        self,
        bag_id: str,
        patient_id: str,
        cross_match_id: Optional[str] = None,
        status: CrossMatchStatus = CrossMatchStatus.COMPATIBLE,
        performed_at: Optional[datetime] = None,
    ) -> CrossMatchResult:
        """生成单个配血记录。

        Args:
            bag_id: 血袋编号
            patient_id: 患者编号
            cross_match_id: 配血记录编号，默认自动生成
            status: 配血结果状态
            performed_at: 配血时间，默认当前时间前推

        Returns:
            CrossMatchResult 对象
        """
        if cross_match_id is None:
            cross_match_id = self.simulator.generate_id("CM")

        if performed_at is None:
            performed_at = self.simulator.generate_past_date(days_ago=1, max_days_ago=30)

        method = random.choice(self.CROSS_MATCH_METHODS)
        technician = self.simulator.generate_name()
        notes = "" if status == CrossMatchStatus.COMPATIBLE else "主侧凝集阳性"

        return CrossMatchResult(
            result_id=cross_match_id,
            bag_id=bag_id,
            patient_id=patient_id,
            cross_match_at=performed_at,
            method=method,
            status=status,
            operator=technician,
            notes=notes,
        )

    def generate_batch(
        self,
        bag_patient_pairs: List[tuple],
    ) -> List[CrossMatchResult]:
        """批量生成配血记录。

        Args:
            bag_patient_pairs: [(bag_id, patient_id), ...] 列表

        Returns:
            CrossMatchResult 对象列表
        """
        results = []
        for bag_id, patient_id in bag_patient_pairs:
            results.append(self.generate(bag_id=bag_id, patient_id=patient_id))
        return results

    def generate_incomplete(
        self,
        bag_id: str,
        patient_id: str,
    ) -> CrossMatchResult:
        """生成配血未完成的记录。

        Args:
            bag_id: 血袋编号
            patient_id: 患者编号

        Returns:
            状态为 incomplete 的 CrossMatchResult
        """
        return self.generate(
            bag_id=bag_id,
            patient_id=patient_id,
            status=CrossMatchStatus.INCOMPLETE,
        )
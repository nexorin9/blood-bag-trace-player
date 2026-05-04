"""血袋数据生成器。"""
import random
from datetime import datetime, timedelta
from typing import List, Optional

from models.blood_bag import BloodBag
from models.enums import BagStatus
from simulator.base_simulator import BaseSimulator, get_default_simulator


class BloodBagGenerator:
    """血袋数据生成器。

    Attributes:
        simulator: 基础模拟器实例
        status_distribution: 血袋状态分布
    """

    # 血袋状态分布（输血科日常场景）
    STATUS_DISTRIBUTION = {
        BagStatus.COLLECTED: 0.05,
        BagStatus.PROCESSED: 0.10,
        BagStatus.STORED: 0.35,
        BagStatus.RESERVED: 0.15,
        BagStatus.OUTBOUND: 0.10,
        BagStatus.TRANSFUSED: 0.20,
        BagStatus.DISCARDED: 0.03,
        BagStatus.QUARANTINE: 0.02,
    }

    # 储存单元前缀
    STORAGE_PREFIXES = ["K", "F", "R"]  # K=冷库, F=冷冻, R=冷藏

    def __init__(self, simulator: Optional[BaseSimulator] = None):
        """初始化血袋生成器。

        Args:
            simulator: 基础模拟器实例，默认全局实例
        """
        self.simulator = simulator or get_default_simulator()

    def _select_status(self) -> BagStatus:
        """根据分布选择状态。"""
        r = random.random()
        cumulative = 0.0
        for status, prob in self.STATUS_DISTRIBUTION.items():
            cumulative += prob
            if r < cumulative:
                return status
        return BagStatus.STORED

    def generate_storage_unit(self) -> str:
        """生成储存单元编号。

        Returns:
            格式：前缀+数字（如 K-001, F-002）
        """
        prefix = random.choice(self.STORAGE_PREFIXES)
        number = random.randint(1, 999)
        return f"{prefix}-{number:03d}"

    def generate(
        self,
        bag_id: Optional[str] = None,
        donor_id: Optional[str] = None,
        abo: Optional[str] = None,
        rh: Optional[str] = None,
    ) -> BloodBag:
        """生成单个血袋数据。

        Args:
            bag_id: 指定血袋编号，默认自动生成
            donor_id: 指定献血者编号
            abo: 指定ABO血型，默认随机
            rh: 指定Rh血型，默认随机

        Returns:
            BloodBag 对象
        """
        if bag_id is None:
            bag_id = self.simulator.generate_id("BAG")

        if donor_id is None:
            donor_id = self.simulator.generate_id("DONOR")

        # 如果未指定血型，从献血者继承（实际场景中血袋血型与献血者一致）
        if abo is None:
            abo = random.choice(["A", "B", "AB", "O"])
        if rh is None:
            rh = "+" if random.random() < 0.995 else "-"

        status = self._select_status()

        # 采集时间：最近35天内
        collected_at = self.simulator.generate_past_date(days_ago=1, max_days_ago=35)

        # 失效时间：采集后42天（标准保存期）
        expires_at = collected_at + timedelta(days=42)

        storage_unit = self.generate_storage_unit()

        return BloodBag(
            bag_id=bag_id,
            donor_id=donor_id,
            abo=abo,
            rh=rh,
            collected_at=collected_at,
            expires_at=expires_at,
            storage_unit=storage_unit,
            status=status.value,
        )

    def generate_from_donor(
        self,
        donor_id: str,
        abo: str,
        rh: str,
        bag_id: Optional[str] = None,
    ) -> BloodBag:
        """从献血者信息生成血袋（血型继承自献血者）。

        Args:
            donor_id: 献血者编号
            abo: ABO血型
            rh: Rh血型
            bag_id: 指定血袋编号，默认自动生成

        Returns:
            BloodBag 对象
        """
        return self.generate(bag_id=bag_id, donor_id=donor_id, abo=abo, rh=rh)

    def generate_batch(self, count: int) -> List[BloodBag]:
        """批量生成血袋数据。

        Args:
            count: 生成数量

        Returns:
            BloodBag 对象列表
        """
        return [self.generate() for _ in range(count)]

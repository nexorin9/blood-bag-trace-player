"""献血者数据生成器。"""
import random
from datetime import datetime, timedelta
from typing import List, Optional

from models.donor import Donor
from models.enums import BagStatus
from simulator.base_simulator import BaseSimulator, get_default_simulator


class DonorGenerator:
    """献血者数据生成器。

    Attributes:
        simulator: 基础模拟器实例
        abo_distribution: ABO血型分布比例
        rh_distribution: Rh血型分布比例
    """

    # ABO血型分布（中国人群近似值）
    ABO_DISTRIBUTION = {
        "A": 0.28,
        "B": 0.27,
        "O": 0.33,
        "AB": 0.12,
    }

    # Rh血型分布（汉族人群约99.5%为阳性）
    RH_DISTRIBUTION = {
        "+": 0.995,
        "-": 0.005,
    }

    def __init__(self, simulator: Optional[BaseSimulator] = None):
        """初始化献血者生成器。

        Args:
            simulator: 基础模拟器实例，默认全局实例
        """
        self.simulator = simulator or get_default_simulator()

    def generate_abo(self) -> str:
        """根据分布生成ABO血型。

        Returns:
            ABO血型（A/B/AB/O）
        """
        r = random.random()
        cumulative = 0.0
        for abo, prob in self.ABO_DISTRIBUTION.items():
            cumulative += prob
            if r < cumulative:
                return abo
        return "O"

    def generate_rh(self) -> str:
        """根据分布生成Rh血型。

        Returns:
            Rh血型（+/s）
        """
        r = random.random()
        cumulative = 0.0
        for rh, prob in self.RH_DISTRIBUTION.items():
            cumulative += prob
            if r < cumulative:
                return rh
        return "+"

    def generate(self, donor_id: Optional[str] = None) -> Donor:
        """生成单个献血者数据。

        Args:
            donor_id: 指定ID，默认自动生成

        Returns:
            Donor 对象
        """
        if donor_id is None:
            donor_id = self.simulator.generate_id("DONOR")

        name = self.simulator.generate_name()
        abo = self.generate_abo()
        rh = self.generate_rh()
        blood_type_code = self.simulator.generate_blood_type_code(abo, rh)

        # 献血时间：最近一次在30-365天前
        collected_at = self.simulator.generate_past_date(days_ago=30, max_days_ago=365)

        return Donor(
            donor_id=donor_id,
            name=name,
            abo=abo,
            rh=rh,
            collected_at=collected_at,
            blood_type_code=blood_type_code,
        )

    def generate_batch(self, count: int) -> List[Donor]:
        """批量生成献血者数据。

        Args:
            count: 生成数量

        Returns:
            Donor 对象列表
        """
        return [self.generate() for _ in range(count)]

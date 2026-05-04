"""患者数据生成器。"""
import random
from datetime import datetime
from typing import List, Optional

from models.patient import Patient
from simulator.base_simulator import BaseSimulator, get_default_simulator


class PatientGenerator:
    """患者数据生成器。

    Attributes:
        simulator: 基础模拟器实例
    """

    # 常见科室
    DEPTS = [
        "血液科", "肿瘤科", "心内科", "呼吸科", "消化科",
        "肾内科", "神经内科", "普外科", "骨科", "泌尿科",
        "妇产科", "儿科", "ICU", "急诊科", "老年科",
    ]

    # 血型分布（患者人群，与献血者略有不同）
    ABO_DISTRIBUTION = {
        "A": 0.28,
        "B": 0.27,
        "O": 0.33,
        "AB": 0.12,
    }

    # Rh血型分布
    RH_DISTRIBUTION = {
        "+": 0.99,
        "-": 0.01,
    }

    def __init__(self, simulator: Optional[BaseSimulator] = None):
        """初始化患者生成器。

        Args:
            simulator: 基础模拟器实例，默认全局实例
        """
        self.simulator = simulator or get_default_simulator()

    def generate_abo(self) -> str:
        """根据分布生成ABO血型。"""
        r = random.random()
        cumulative = 0.0
        for abo, prob in self.ABO_DISTRIBUTION.items():
            cumulative += prob
            if r < cumulative:
                return abo
        return "O"

    def generate_rh(self) -> str:
        """根据分布生成Rh血型。"""
        r = random.random()
        cumulative = 0.0
        for rh, prob in self.RH_DISTRIBUTION.items():
            cumulative += prob
            if r < cumulative:
                return rh
        return "+"

    def generate_dept(self) -> str:
        """随机选择科室。"""
        return random.choice(self.DEPTS)

    def generate_bed_no(self, dept: str) -> str:
        """生成床位号。

        Args:
            dept: 科室名称

        Returns:
            床位号（如 01-床, 05-床）
        """
        floor = random.randint(1, 20)
        room = random.randint(1, 50)
        bed = random.randint(1, 6)
        return f"{floor:02d}-{room:02d}-{bed}"

    def generate(
        self,
        patient_id: Optional[str] = None,
    ) -> Patient:
        """生成单个患者数据。

        Args:
            patient_id: 指定患者编号，默认自动生成

        Returns:
            Patient 对象
        """
        if patient_id is None:
            patient_id = self.simulator.generate_id("PAT")

        name = self.simulator.generate_name()
        abo = self.generate_abo()
        rh = self.generate_rh()
        dept = self.generate_dept()
        bed_no = self.generate_bed_no(dept)

        return Patient(
            patient_id=patient_id,
            name=name,
            abo=abo,
            rh=rh,
            bed_no=bed_no,
            dept=dept,
        )

    def generate_batch(self, count: int) -> List[Patient]:
        """批量生成患者数据。

        Args:
            count: 生成数量

        Returns:
            Patient 对象列表
        """
        return [self.generate() for _ in range(count)]

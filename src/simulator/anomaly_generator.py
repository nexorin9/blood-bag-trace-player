"""异常数据生成器 — 生成各种输血异常场景用于测试规则引擎。"""
import random
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

from models.enums import BagStatus, CrossMatchStatus, ReactionSeverity
from simulator.base_simulator import BaseSimulator, get_default_simulator


class AnomalyGenerator:
    """异常数据生成器。

    生成以下异常场景用于测试规则引擎：
    1. 温度超标（StorageTemperatureAnomaly）
    2. 过期出库（BagExpiryAnomaly）
    3. 血型不合（BloodTypeMismatchAnomaly）
    4. 配血未完成（CrossMatchIncompleteAnomaly）
    5. 反应记录延迟（ReactionDelayAnomaly）

    Attributes:
        simulator: 基础模拟器实例
    """

    def __init__(self, simulator: Optional[BaseSimulator] = None):
        """初始化异常数据生成器。

        Args:
            simulator: 基础模拟器实例，默认全局实例
        """
        self.simulator = simulator or get_default_simulator()

    # ABO 兼容性表（阴性者特殊处理）
    ABO_COMPATIBILITY = {
        ("A", "A"): True,
        ("A", "O"): True,
        ("A", "AB"): False,
        ("A", "B"): False,
        ("B", "B"): True,
        ("B", "O"): True,
        ("B", "AB"): False,
        ("B", "A"): False,
        ("O", "O"): True,
        ("O", "A"): True,
        ("O", "B"): True,
        ("O", "AB"): True,
        ("AB", "AB"): True,
        ("AB", "A"): False,
        ("AB", "B"): False,
        ("AB", "O"): False,
    }

    def generate_blood_type_mismatch_pair(
        self,
        donor_abo: str,
        donor_rh: str,
    ) -> tuple:
        """生成血型不合的献血者和患者组合。

        Args:
            donor_abo: 献血者ABO血型
            donor_rh: 献血者Rh血型

        Returns:
            (patient_abo, patient_rh) 不兼容的血型组合
        """
        # ABO 不合：O型给A/B/AB型，或者A/B给AB型
        if donor_abo == "O":
            patient_abo = random.choice(["A", "B", "AB"])
        elif donor_abo == "A":
            patient_abo = random.choice(["B", "AB"])
        elif donor_abo == "B":
            patient_abo = random.choice(["A", "AB"])
        else:  # AB
            patient_abo = random.choice(["A", "B", "O"])

        # Rh不合：Rh阴性给Rh阳性（但 Rh+ 给 Rh- 也有问题）
        if donor_rh == "-":
            patient_rh = "+"
        else:
            patient_rh = "-"

        return (patient_abo, patient_rh)

    def generate_expired_bag(self) -> Dict[str, Any]:
        """生成过期血袋数据。

        Returns:
            包含 expires_at（已过期）和 out_time（已出库）的字典
        """
        # 失效日期：已过期（如30天前）
        expires_at = self.simulator.generate_past_date(days_ago=5, max_days_ago=30)

        # 出库时间：失效之后
        out_time = expires_at + timedelta(hours=random.randint(1, 48))

        return {
            "expires_at": expires_at,
            "out_time": out_time,
        }

    def generate_temperature_exceed_log(
        self,
        unit_id: str,
        start_time: datetime,
        exceed_minutes: int = 45,
    ) -> List[dict]:
        """生成温度超标日志。

        规则：温度 > 4°C 超过 30 分钟视为异常

        Args:
            unit_id: 储存单元编号
            start_time: 开始时间
            exceed_minutes: 超标持续分钟数

        Returns:
            温度日志列表
        """
        logs = []
        interval_minutes = 10
        total_records = exceed_minutes // interval_minutes

        for i in range(total_records):
            timestamp = start_time + timedelta(minutes=i * interval_minutes)
            # 温度 > 4°C
            temperature = round(random.uniform(4.5, 8.0), 1)
            logs.append({
                "timestamp": timestamp,
                "temperature": temperature,
                "unit_id": unit_id,
            })

        return logs

    def generate_reaction_delay(
        self,
        transfusion_end_time: datetime,
        delay_minutes: int = 45,
    ) -> datetime:
        """生成延迟的反应记录时间。

        规则：输血结束后超过 30 分钟未记录反应视为延迟

        Args:
            transfusion_end_time: 输血结束时间
            delay_minutes: 延迟分钟数

        Returns:
            反应记录时间（延迟）
        """
        return transfusion_end_time + timedelta(minutes=delay_minutes)

    def generate_cross_match_incomplete_case(
        self,
        bag_id: str,
        patient_id: str,
    ) -> Dict[str, Any]:
        """生成配血未完成的案例数据。

        Args:
            bag_id: 血袋编号
            patient_id: 患者编号

        Returns:
            包含配血未完成状态的字典
        """
        cross_match_id = self.simulator.generate_id("CM")
        performed_at = self.simulator.generate_past_date(days_ago=1, max_days_ago=7)

        return {
            "cross_match_id": cross_match_id,
            "bag_id": bag_id,
            "patient_id": patient_id,
            "status": CrossMatchStatus.INCOMPLETE,
            "performed_at": performed_at,
            "technician": self.simulator.generate_name(),
            "notes": "配血未完成，原因待查",
        }

    def generate_anomaly_dataset(
        self,
        n_normal: int = 10,
        n_temperature_exceed: int = 3,
        n_expired: int = 2,
        n_blood_type_mismatch: int = 3,
        n_crossmatch_incomplete: int = 2,
        n_reaction_delay: int = 2,
    ) -> Dict[str, List[Dict[str, Any]]]:
        """生成完整的异常测试数据集。

        Args:
            n_normal: 正常血袋数量
            n_temperature_exceed: 温度超标案例数
            n_expired: 过期出库案例数
            n_blood_type_mismatch: 血型不合案例数
            n_crossmatch_incomplete: 配血未完成案例数
            n_reaction_delay: 反应延迟案例数

        Returns:
            包含各类异常数据的字典
        """
        dataset = {
            "temperature_exceed": [],
            "expired": [],
            "blood_type_mismatch": [],
            "crossmatch_incomplete": [],
            "reaction_delay": [],
        }

        # 温度超标案例
        for i in range(n_temperature_exceed):
            unit_id = self.simulator.generate_id("UNIT")
            start_time = self.simulator.generate_past_date(days_ago=7, max_days_ago=30)
            logs = self.generate_temperature_exceed_log(unit_id, start_time, exceed_minutes=45)
            dataset["temperature_exceed"].append({
                "unit_id": unit_id,
                "logs": logs,
            })

        # 过期出库案例
        for i in range(n_expired):
            expires_data = self.generate_expired_bag()
            dataset["expired"].append({
                "bag_id": self.simulator.generate_id("BAG"),
                **expires_data,
            })

        # 血型不合案例
        for i in range(n_blood_type_mismatch):
            donor_abo = random.choice(["A", "B", "O", "AB"])
            donor_rh = random.choice(["+", "-"])
            patient_abo, patient_rh = self.generate_blood_type_mismatch_pair(donor_abo, donor_rh)

            dataset["blood_type_mismatch"].append({
                "donor_abo": donor_abo,
                "donor_rh": donor_rh,
                "patient_abo": patient_abo,
                "patient_rh": patient_rh,
            })

        # 配血未完成案例
        for i in range(n_crossmatch_incomplete):
            case = self.generate_cross_match_incomplete_case(
                self.simulator.generate_id("BAG"),
                self.simulator.generate_id("PATIENT"),
            )
            dataset["crossmatch_incomplete"].append(case)

        # 反应延迟案例
        for i in range(n_reaction_delay):
            transfusion_end = self.simulator.generate_past_date(days_ago=1, max_days_ago=14)
            reaction_record_time = self.generate_reaction_delay(transfusion_end, delay_minutes=45)
            dataset["reaction_delay"].append({
                "transfusion_end_time": transfusion_end,
                "reaction_record_time": reaction_record_time,
            })

        return dataset
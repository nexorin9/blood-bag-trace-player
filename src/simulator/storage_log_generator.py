"""储存温度日志数据生成器。"""
import random
from datetime import datetime, timedelta
from typing import List, Optional

from models.storage import StorageUnit
from simulator.base_simulator import BaseSimulator, get_default_simulator


class StorageLogGenerator:
    """储存温度日志数据生成器。

    生成血库冰箱的温度监控日志，用于测试温度异常检测。

    Attributes:
        simulator: 基础模拟器实例
    """

    # 正常温度范围（摄氏度）
    NORMAL_TEMP_MIN = 2.0
    NORMAL_TEMP_MAX = 6.0

    # 异常温度范围
    ABNORMAL_TEMP_MIN = -1.0
    ABNORMAL_TEMP_MAX = 10.0

    def __init__(self, simulator: Optional[BaseSimulator] = None):
        """初始化储存温度日志生成器。

        Args:
            simulator: 基础模拟器实例，默认全局实例
        """
        self.simulator = simulator or get_default_simulator()

    def generate_normal_log(
        self,
        unit_id: str,
        start_time: datetime,
        duration_hours: int = 24,
        interval_minutes: int = 30,
    ) -> List[dict]:
        """生成正常温度日志。

        Args:
            unit_id: 储存单元编号
            start_time: 开始时间
            duration_hours: 持续小时数
            interval_minutes: 记录间隔（分钟）

        Returns:
            温度日志列表，每条记录包含 timestamp, temperature, unit_id
        """
        logs = []
        current_time = start_time
        end_time = start_time + timedelta(hours=duration_hours)

        while current_time <= end_time:
            # 正常温度：2-6°C 之间波动
            temperature = round(random.uniform(self.NORMAL_TEMP_MIN, self.NORMAL_TEMP_MAX), 1)
            logs.append({
                "timestamp": current_time,
                "temperature": temperature,
                "unit_id": unit_id,
            })
            current_time += timedelta(minutes=interval_minutes)

        return logs

    def generate_anomaly_log(
        self,
        unit_id: str,
        start_time: datetime,
        anomaly_start_hour: int = 8,
        anomaly_duration_hours: int = 2,
        peak_temp: float = 8.0,
    ) -> List[dict]:
        """生成温度超标日志（异常场景）。

        用于测试温度超标检测规则：
        - 温度 > 4°C 超过 30 分钟

        Args:
            unit_id: 储存单元编号
            start_time: 开始时间
            anomaly_start_hour: 异常开始时间（第N小时）
            anomaly_duration_hours: 异常持续时间
            peak_temp: 峰值温度

        Returns:
            温度日志列表
        """
        logs = []
        interval_minutes = 30

        # 异常开始时间
        anomaly_start = start_time + timedelta(hours=anomaly_start_hour)
        anomaly_end = anomaly_start + timedelta(hours=anomaly_duration_hours)

        current_time = start_time
        end_time = start_time + timedelta(hours=duration_hours if 'duration_hours' in locals() else 24)

        while current_time <= end_time:
            if anomaly_start <= current_time <= anomaly_end:
                # 异常期间：温度 > 4°C
                # 模拟温度逐渐上升再下降
                progress = (current_time - anomaly_start).total_seconds() / 3600
                if progress < anomaly_duration_hours / 2:
                    # 前半段：温度上升
                    temperature = round(4.0 + (peak_temp - 4.0) * (progress / (anomaly_duration_hours / 2)), 1)
                else:
                    # 后半段：温度下降
                    temperature = round(peak_temp - (peak_temp - 4.0) * ((progress - anomaly_duration_hours / 2) / (anomaly_duration_hours / 2)), 1)
            else:
                # 正常期间
                temperature = round(random.uniform(self.NORMAL_TEMP_MIN, self.NORMAL_TEMP_MAX), 1)

            logs.append({
                "timestamp": current_time,
                "temperature": temperature,
                "unit_id": unit_id,
            })
            current_time += timedelta(minutes=interval_minutes)

        return logs

    def generate_for_storage_unit(
        self,
        storage_unit: StorageUnit,
        include_anomaly: bool = False,
        anomaly_probability: float = 0.15,
    ) -> List[dict]:
        """为储存单元生成温度日志。

        Args:
            storage_unit: 储存单元
            include_anomaly: 是否包含异常
            anomaly_probability: 异常概率（当 include_anomaly=False 时生效）

        Returns:
            温度日志列表
        """
        if not include_anomaly and random.random() > anomaly_probability:
            include_anomaly = True

        # 使用入库时间作为开始时间
        start_time = storage_unit.in_time

        # 结束时间：出库时间或当前时间
        end_time = storage_unit.out_time if storage_unit.out_time else datetime.now()
        duration_hours = max(1, (end_time - start_time).total_seconds() / 3600)

        if include_anomaly:
            anomaly_start = random.randint(1, int(duration_hours) - 2)
            logs = self.generate_anomaly_log(
                unit_id=storage_unit.unit_id,
                start_time=start_time,
                anomaly_start_hour=anomaly_start,
                anomaly_duration_hours=1,
                peak_temp=random.uniform(6.0, 9.0),
            )
        else:
            logs = self.generate_normal_log(
                unit_id=storage_unit.unit_id,
                start_time=start_time,
                duration_hours=duration_hours,
                interval_minutes=30,
            )

        return logs

    def generate_batch(
        self,
        storage_units: List[StorageUnit],
        anomaly_ratio: float = 0.15,
    ) -> List[dict]:
        """批量生成储存单元的温度日志。

        Args:
            storage_units: 储存单元列表
            anomaly_ratio: 异常比例

        Returns:
            所有温度日志列表
        """
        all_logs = []
        for unit in storage_units:
            include_anomaly = random.random() < anomaly_ratio
            logs = self.generate_for_storage_unit(
                storage_unit=unit,
                include_anomaly=include_anomaly,
            )
            all_logs.extend(logs)

        return all_logs
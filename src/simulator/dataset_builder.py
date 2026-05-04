"""完整数据集生成器 — 组装 donors + bags + patients + events + storage_logs + cross_match + anomalies。"""
import json
import csv
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path

from models import (
    Donor,
    BloodBag,
    Patient,
    TransfusionEvent,
    StorageUnit,
    BagDonorRelation,
    PatientBagRelation,
    CrossMatchResult,
    TransfusionReaction,
)
from models.enums import BagStatus, CrossMatchStatus, ReactionSeverity, TransfusionOutcome
from simulator import (
    BaseSimulator,
    DonorGenerator,
    BloodBagGenerator,
    PatientGenerator,
    CrossMatchGenerator,
    TransfusionEventGenerator,
    StorageLogGenerator,
    AnomalyGenerator,
)


class DatasetBuilder:
    """完整数据集生成器。

    组装输血科模拟数据：
    - 献血者
    - 血袋
    - 患者
    - 配血记录
    - 输血事件
    - 储存单元（带温度日志）
    - 异常数据（可选）

    Attributes:
        seed: 随机种子
        base_simulator: 基础模拟器
    """

    def __init__(self, seed: Optional[int] = None):
        """初始化数据集生成器。

        Args:
            seed: 随机种子，用于可重现性
        """
        self.seed = seed
        self.base_simulator = BaseSimulator(seed=seed)

        # 各模块生成器
        self.donor_gen = DonorGenerator(simulator=self.base_simulator)
        self.bag_gen = BloodBagGenerator(simulator=self.base_simulator)
        self.patient_gen = PatientGenerator(simulator=self.base_simulator)
        self.cross_match_gen = CrossMatchGenerator(simulator=self.base_simulator)
        self.event_gen = TransfusionEventGenerator(simulator=self.base_simulator)
        self.storage_log_gen = StorageLogGenerator(simulator=self.base_simulator)
        self.anomaly_gen = AnomalyGenerator(simulator=self.base_simulator)

        # 生成的数据
        self.donors: List[Donor] = []
        self.bags: List[BloodBag] = []
        self.patients: List[Patient] = []
        self.cross_matches: List[CrossMatchResult] = []
        self.transfusion_events: List[TransfusionEvent] = []
        self.storage_units: List[StorageUnit] = []
        self.storage_logs: List[dict] = []
        self.anomalies: Dict[str, List] = {
            "temperature_exceed": [],
            "expired": [],
            "blood_type_mismatch": [],
            "crossmatch_incomplete": [],
            "reaction_delay": [],
        }

        # 关系映射
        self._bag_to_donor: Dict[str, str] = {}
        self._bag_to_patient: Dict[str, str] = {}
        self._patient_to_bags: Dict[str, List[str]] = {}

    def generate(
        self,
        n_donors: int = 20,
        n_bags: int = 50,
        n_patients: int = 100,
        n_events: int = 80,
        include_anomalies: bool = True,
        anomaly_ratio: float = 0.15,
    ) -> Dict[str, Any]:
        """生成完整数据集。

        Args:
            n_donors: 献血者数量
            n_bags: 血袋数量
            n_patients: 患者数量
            n_events: 输血事件数量（应 <= n_bags）
            include_anomalies: 是否生成异常数据
            anomaly_ratio: 异常比例

        Returns:
            完整数据集字典
        """
        # 1. 生成献血者
        self.donors = self.donor_gen.generate_batch(n_donors)

        # 2. 生成血袋（从献血者继承血型）
        self.bags = []
        for i in range(n_bags):
            # 血袋的献血者
            donor = self.donors[i % len(self.donors)]
            bag = self.bag_gen.generate_from_donor(
                donor_id=donor.donor_id,
                abo=donor.abo,
                rh=donor.rh,
            )
            self.bags.append(bag)
            self._bag_to_donor[bag.bag_id] = donor.donor_id

        # 3. 生成患者
        self.patients = self.patient_gen.generate_batch(n_patients)

        # 4. 生成储存单元
        self._generate_storage_units()

        # 5. 生成配血记录 + 输血事件
        self._generate_transfusion_events(n_events)

        # 6. 生成温度日志
        self._generate_storage_logs()

        # 7. 可选：生成异常数据
        if include_anomalies:
            self._generate_anomalies(anomaly_ratio)

        return self.to_dict()

    def _generate_storage_units(self) -> None:
        """为每个血袋生成储存单元。"""
        self.storage_units = []
        for bag in self.bags:
            # 入库时间：采集后1-3天
            collected_at = bag.collected_at
            in_time = collected_at + timedelta(days=random_days(1, 3))
            # 出库时间：失效前
            out_time = None
            if bag.status in [BagStatus.OUTBOUND.value, BagStatus.TRANSFUSED.value]:
                out_time = in_time + timedelta(days=random_days(1, 35))

            unit = StorageUnit(
                unit_id=f"{bag.storage_unit}",
                temperature=2.0,
                in_time=in_time,
                out_time=out_time,
                bag_id=bag.bag_id,
            )
            self.storage_units.append(unit)

    def _generate_transfusion_events(self, n_events: int) -> None:
        """生成配血记录和输血事件。"""
        self.cross_matches = []
        self.transfusion_events = []

        # 确保有足够的血袋和患者
        n = min(n_events, len(self.bags), len(self.patients))

        for i in range(n):
            bag = self.bags[i % len(self.bags)]
            patient = self.patients[i % len(self.patients)]

            # 配血记录
            cross_match = self.cross_match_gen.generate(
                bag_id=bag.bag_id,
                patient_id=patient.patient_id,
                status=CrossMatchStatus.COMPATIBLE,
            )
            self.cross_matches.append(cross_match)

            # 输血事件（从血袋出库时间开始）
            start_time = self._get_bag_outbound_time(bag) if bag.status in [BagStatus.OUTBOUND.value, BagStatus.TRANSFUSED.value] else None
            if start_time is None:
                start_time = self.base_simulator.generate_past_date(days_ago=1, max_days_ago=30)

            event = self.event_gen.generate(
                bag_id=bag.bag_id,
                patient_id=patient.patient_id,
                start_time=start_time,
            )
            self.transfusion_events.append(event)

            # 维护关系
            if patient.patient_id not in self._patient_to_bags:
                self._patient_to_bags[patient.patient_id] = []
            self._patient_to_bags[patient.patient_id].append(bag.bag_id)
            self._bag_to_patient[bag.bag_id] = patient.patient_id

    def _get_bag_outbound_time(self, bag: BloodBag) -> Optional[datetime]:
        """获取血袋出库时间。"""
        for unit in self.storage_units:
            if unit.bag_id == bag.bag_id and unit.out_time:
                return unit.out_time
        return None

    def _generate_storage_logs(self) -> None:
        """为储存单元生成温度日志。"""
        self.storage_logs = self.storage_log_gen.generate_batch(
            storage_units=self.storage_units,
            anomaly_ratio=0.15,
        )

    def _generate_anomalies(self, anomaly_ratio: float) -> None:
        """生成异常数据。"""
        import random
        random.seed(self.seed)

        self.anomalies = {
            "temperature_exceed": [],
            "expired": [],
            "blood_type_mismatch": [],
            "crossmatch_incomplete": [],
            "reaction_delay": [],
        }

        # 温度超标异常：随机选择一些血袋
        n_temp = int(len(self.bags) * anomaly_ratio)
        for i in random.sample(range(len(self.bags)), min(n_temp, len(self.bags))):
            bag = self.bags[i]
            unit = self.storage_units[i]
            # 生成温度超标日志
            start_time = unit.in_time
            exceed_logs = self.anomaly_gen.generate_temperature_exceed_log(
                unit_id=unit.unit_id,
                start_time=start_time,
                exceed_minutes=45,
            )
            self.anomalies["temperature_exceed"].append({
                "bag_id": bag.bag_id,
                "unit_id": unit.unit_id,
                "logs": exceed_logs,
            })
            # 更新 storage_logs
            self.storage_logs.extend(exceed_logs)

        # 过期出库异常
        n_expired = max(1, int(len(self.bags) * anomaly_ratio * 0.5))
        for i in range(n_expired):
            if i >= len(self.bags):
                break
            bag = self.bags[i]
            expires_data = self.anomaly_gen.generate_expired_bag()
            self.anomalies["expired"].append({
                "bag_id": bag.bag_id,
                **expires_data,
            })

        # 血型不合异常
        n_mismatch = max(1, int(len(self.bags) * anomaly_ratio * 0.5))
        for i in range(n_mismatch):
            if i >= len(self.donors):
                break
            donor = self.donors[i]
            patient_abo, patient_rh = self.anomaly_gen.generate_blood_type_mismatch_pair(
                donor.abo, donor.rh
            )
            # 找到该献血者的血袋对应的患者
            bag = None
            for b in self.bags:
                if b.donor_id == donor.donor_id:
                    bag = b
                    break
            if bag:
                patient_id = self._bag_to_patient.get(bag.bag_id, f"PAT-MISMATCH-{i}")
                self.anomalies["blood_type_mismatch"].append({
                    "bag_id": bag.bag_id,
                    "donor_abo": donor.abo,
                    "donor_rh": donor.rh,
                    "patient_abo": patient_abo,
                    "patient_rh": patient_rh,
                    "patient_id": patient_id,
                })

        # 配血未完成异常
        n_incomplete = max(1, int(len(self.cross_matches) * anomaly_ratio * 0.5))
        for i in random.sample(range(len(self.cross_matches)), min(n_incomplete, len(self.cross_matches))):
            cm = self.cross_matches[i]
            incomplete_case = self.anomaly_gen.generate_cross_match_incomplete_case(
                bag_id=cm.bag_id,
                patient_id=cm.patient_id,
            )
            self.anomalies["crossmatch_incomplete"].append(incomplete_case)

        # 反应记录延迟异常
        n_delay = max(1, int(len(self.transfusion_events) * anomaly_ratio * 0.5))
        for i in random.sample(range(len(self.transfusion_events)), min(n_delay, len(self.transfusion_events))):
            event = self.transfusion_events[i]
            delay_time = self.anomaly_gen.generate_reaction_delay(
                transfusion_end_time=event.end_time,
                delay_minutes=45,
            )
            self.anomalies["reaction_delay"].append({
                "event_id": event.event_id,
                "bag_id": event.bag_id,
                "patient_id": event.patient_id,
                "transfusion_end_time": event.end_time.isoformat(),
                "reaction_record_time": delay_time.isoformat(),
            })

    def to_dict(self) -> Dict[str, Any]:
        """将数据集转换为字典格式。

        Returns:
            包含所有数据的字典
        """
        return {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "seed": self.seed,
                "counts": {
                    "donors": len(self.donors),
                    "bags": len(self.bags),
                    "patients": len(self.patients),
                    "cross_matches": len(self.cross_matches),
                    "transfusion_events": len(self.transfusion_events),
                    "storage_units": len(self.storage_units),
                    "storage_logs": len(self.storage_logs),
                },
            },
            "donors": [d.to_dict() if hasattr(d, 'to_dict') else self._donor_to_dict(d) for d in self.donors],
            "bags": [b.to_dict() if hasattr(b, 'to_dict') else self._bag_to_dict(b) for b in self.bags],
            "patients": [p.to_dict() if hasattr(p, 'to_dict') else self._patient_to_dict(p) for p in self.patients],
            "cross_matches": [cm.to_dict() if hasattr(cm, 'to_dict') else self._crossmatch_to_dict(cm) for cm in self.cross_matches],
            "transfusion_events": [e.to_dict() if hasattr(e, 'to_dict') else self._event_to_dict(e) for e in self.transfusion_events],
            "storage_units": [u.to_dict() if hasattr(u, 'to_dict') else self._storage_to_dict(u) for u in self.storage_units],
            "storage_logs": [self._log_to_dict(log) for log in self.storage_logs],
            "anomalies": self._serialize_anomalies(self.anomalies),
        }

    def _donor_to_dict(self, donor: Donor) -> dict:
        """Donor 转 dict。"""
        return {
            "donor_id": donor.donor_id,
            "name": donor.name,
            "abo": donor.abo,
            "rh": donor.rh,
            "collected_at": donor.collected_at.isoformat() if isinstance(donor.collected_at, datetime) else donor.collected_at,
            "blood_type_code": donor.blood_type_code,
        }

    def _bag_to_dict(self, bag: BloodBag) -> dict:
        """BloodBag 转 dict。"""
        return {
            "bag_id": bag.bag_id,
            "donor_id": bag.donor_id,
            "abo": bag.abo,
            "rh": bag.rh,
            "collected_at": bag.collected_at.isoformat() if isinstance(bag.collected_at, datetime) else bag.collected_at,
            "expires_at": bag.expires_at.isoformat() if isinstance(bag.expires_at, datetime) else bag.expires_at,
            "storage_unit": bag.storage_unit,
            "status": bag.status,
        }

    def _patient_to_dict(self, patient: Patient) -> dict:
        """Patient 转 dict。"""
        return {
            "patient_id": patient.patient_id,
            "name": patient.name,
            "bed_no": patient.bed_no,
            "dept": patient.dept,
            "abo": patient.abo,
            "rh": patient.rh,
        }

    def _crossmatch_to_dict(self, cm: CrossMatchResult) -> dict:
        """CrossMatchResult 转 dict。"""
        return {
            "result_id": cm.result_id,
            "bag_id": cm.bag_id,
            "patient_id": cm.patient_id,
            "cross_match_at": cm.cross_match_at.isoformat() if isinstance(cm.cross_match_at, datetime) else cm.cross_match_at,
            "method": cm.method,
            "status": cm.status.value if hasattr(cm.status, 'value') else cm.status,
            "operator": cm.operator,
            "notes": cm.notes,
        }

    def _event_to_dict(self, event: TransfusionEvent) -> dict:
        """TransfusionEvent 转 dict。"""
        return {
            "event_id": event.event_id,
            "bag_id": event.bag_id,
            "patient_id": event.patient_id,
            "start_time": event.start_time.isoformat() if isinstance(event.start_time, datetime) else event.start_time,
            "end_time": event.end_time.isoformat() if isinstance(event.end_time, datetime) else event.end_time,
            "flow_rate": event.flow_rate,
            "reaction_record": event.reaction_record,
            "nurse_id": event.nurse_id,
        }

    def _log_to_dict(self, log: dict) -> dict:
        """Storage log 转 dict。"""
        result = dict(log)
        if isinstance(result.get('timestamp'), datetime):
            result['timestamp'] = result['timestamp'].isoformat()
        return result

    def _storage_to_dict(self, unit: StorageUnit) -> dict:
        """StorageUnit 转 dict。"""
        return {
            "unit_id": unit.unit_id,
            "temperature": unit.temperature,
            "in_time": unit.in_time.isoformat() if isinstance(unit.in_time, datetime) else unit.in_time,
            "out_time": unit.out_time.isoformat() if isinstance(unit.out_time, datetime) else unit.out_time,
            "bag_id": unit.bag_id,
        }

    def _serialize_anomalies(self, anomalies: dict) -> dict:
        """序列化异常数据，确保 datetime 等对象可 JSON 序列化。"""
        import copy
        result = {}
        for key, items in anomalies.items():
            if isinstance(items, list):
                result[key] = []
                for item in items:
                    if isinstance(item, dict):
                        serialized = {}
                        for k, v in item.items():
                            if isinstance(v, datetime):
                                serialized[k] = v.isoformat()
                            elif isinstance(v, list):
                                serialized[k] = [l.to_dict() if hasattr(l, 'to_dict') else self._log_to_dict(l) if isinstance(l, dict) else l for l in v]
                            else:
                                serialized[k] = v
                        result[key].append(serialized)
                    else:
                        result[key].append(item)
            else:
                result[key] = items
        return result

    def save_as_json(self, filepath: str) -> None:
        """保存数据集为 JSON 文件。

        Args:
            filepath: 输出文件路径
        """
        data = self.to_dict()

        def json_encoder(obj):
            """JSON encoder for datetime and enum types."""
            if isinstance(obj, datetime):
                return obj.isoformat()
            if hasattr(obj, 'value'):  # Enum
                return obj.value
            raise TypeError(f'Object of type {obj.__class__.__name__} is not JSON serializable')

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=json_encoder)

    def save_as_csv(self, output_dir: str) -> None:
        """保存数据集为 CSV 文件（分文件保存）。

        Args:
            output_dir: 输出目录
        """
        os.makedirs(output_dir, exist_ok=True)

        # donors
        with open(os.path.join(output_dir, 'donors.csv'), 'w', encoding='utf-8', newline='') as f:
            if self.donors:
                writer = csv.DictWriter(f, fieldnames=self._donor_to_dict(self.donors[0]).keys())
                writer.writeheader()
                for d in self.donors:
                    writer.writerow(self._donor_to_dict(d))

        # bags
        with open(os.path.join(output_dir, 'bags.csv'), 'w', encoding='utf-8', newline='') as f:
            if self.bags:
                writer = csv.DictWriter(f, fieldnames=self._bag_to_dict(self.bags[0]).keys())
                writer.writeheader()
                for b in self.bags:
                    writer.writerow(self._bag_to_dict(b))

        # patients
        with open(os.path.join(output_dir, 'patients.csv'), 'w', encoding='utf-8', newline='') as f:
            if self.patients:
                writer = csv.DictWriter(f, fieldnames=self._patient_to_dict(self.patients[0]).keys())
                writer.writeheader()
                for p in self.patients:
                    writer.writerow(self._patient_to_dict(p))

        # transfusion_events
        with open(os.path.join(output_dir, 'transfusion_events.csv'), 'w', encoding='utf-8', newline='') as f:
            if self.transfusion_events:
                writer = csv.DictWriter(f, fieldnames=self._event_to_dict(self.transfusion_events[0]).keys())
                writer.writeheader()
                for e in self.transfusion_events:
                    writer.writerow(self._event_to_dict(e))

        # storage_logs (flattened)
        if self.storage_logs:
            with open(os.path.join(output_dir, 'storage_logs.csv'), 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=self.storage_logs[0].keys())
                writer.writeheader()
                for log in self.storage_logs:
                    row = dict(log)
                    if isinstance(row.get('timestamp'), datetime):
                        row['timestamp'] = row['timestamp'].isoformat()
                    writer.writerow(row)

    def load_from_json(self, filepath: str) -> Dict[str, Any]:
        """从 JSON 文件加载数据集。

        Args:
            filepath: 输入文件路径

        Returns:
            数据集字典
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 重建对象列表
        self.donors = []
        self.bags = []
        self.patients = []
        self.cross_matches = []
        self.transfusion_events = []
        self.storage_units = []
        self.storage_logs = []
        self.anomalies = data.get('anomalies', {})

        # 解析 donors
        for d in data.get('donors', []):
            self.donors.append(Donor(
                donor_id=d['donor_id'],
                name=d['name'],
                abo=d['abo'],
                rh=d['rh'],
                collected_at=datetime.fromisoformat(d['collected_at']),
                blood_type_code=d['blood_type_code'],
            ))

        # 解析 bags
        for b in data.get('bags', []):
            self.bags.append(BloodBag(
                bag_id=b['bag_id'],
                donor_id=b['donor_id'],
                abo=b['abo'],
                rh=b['rh'],
                collected_at=datetime.fromisoformat(b['collected_at']),
                expires_at=datetime.fromisoformat(b['expires_at']),
                storage_unit=b['storage_unit'],
                status=b['status'],
            ))

        # 解析 patients
        for p in data.get('patients', []):
            self.patients.append(Patient(
                patient_id=p['patient_id'],
                name=p['name'],
                bed_no=p['bed_no'],
                dept=p['dept'],
                abo=p['abo'],
                rh=p['rh'],
            ))

        # 解析 transfusion_events
        for e in data.get('transfusion_events', []):
            self.transfusion_events.append(TransfusionEvent(
                event_id=e['event_id'],
                bag_id=e['bag_id'],
                patient_id=e['patient_id'],
                start_time=datetime.fromisoformat(e['start_time']),
                end_time=datetime.fromisoformat(e['end_time']),
                flow_rate=e['flow_rate'],
                reaction_record=e['reaction_record'],
                nurse_id=e['nurse_id'],
            ))

        # 解析 storage_units
        for u in data.get('storage_units', []):
            out_time = None
            if u.get('out_time'):
                out_time = datetime.fromisoformat(u['out_time'])
            self.storage_units.append(StorageUnit(
                unit_id=u['unit_id'],
                temperature=u['temperature'],
                in_time=datetime.fromisoformat(u['in_time']),
                out_time=out_time,
                bag_id=u['bag_id'],
            ))

        # storage_logs
        for log in data.get('storage_logs', []):
            log_copy = dict(log)
            if isinstance(log_copy.get('timestamp'), str):
                log_copy['timestamp'] = datetime.fromisoformat(log_copy['timestamp'])
            self.storage_logs.append(log_copy)

        # cross_matches
        for cm in data.get('cross_matches', []):
            self.cross_matches.append(CrossMatchResult(
                result_id=cm['result_id'],
                bag_id=cm['bag_id'],
                patient_id=cm['patient_id'],
                cross_match_at=datetime.fromisoformat(cm['cross_match_at']),
                method=cm['method'],
                status=CrossMatchStatus(cm['status']),
                operator=cm['operator'],
                notes=cm['notes'],
            ))

        # 重建关系映射
        self._bag_to_donor = {b.bag_id: b.donor_id for b in self.bags}
        self._bag_to_patient = {}
        self._patient_to_bags = {}
        for e in self.transfusion_events:
            self._bag_to_patient[e.bag_id] = e.patient_id
            if e.patient_id not in self._patient_to_bags:
                self._patient_to_bags[e.patient_id] = []
            self._patient_to_bags[e.patient_id].append(e.bag_id)

        return data

    def get_bag_trace(self, bag_id: str) -> Dict[str, Any]:
        """获取单个血袋的完整轨迹。

        Args:
            bag_id: 血袋编号

        Returns:
            血袋轨迹字典
        """
        bag = None
        for b in self.bags:
            if b.bag_id == bag_id:
                bag = b
                break

        if not bag:
            return {}

        donor = None
        for d in self.donors:
            if d.donor_id == bag.donor_id:
                donor = d
                break

        patient_id = self._bag_to_patient.get(bag_id)
        patient = None
        if patient_id:
            for p in self.patients:
                if p.patient_id == patient_id:
                    patient = p
                    break

        # 配血记录
        cm = None
        for c in self.cross_matches:
            if c.bag_id == bag_id:
                cm = c
                break

        # 输血事件
        event = None
        for e in self.transfusion_events:
            if e.bag_id == bag_id:
                event = e
                break

        # 储存单元
        storage = None
        for s in self.storage_units:
            if s.bag_id == bag_id:
                storage = s
                break

        # 温度日志
        logs = [l for l in self.storage_logs if l.get('unit_id') == storage.unit_id] if storage else []

        return {
            "bag": self._bag_to_dict(bag) if bag else None,
            "donor": self._donor_to_dict(donor) if donor else None,
            "patient": self._patient_to_dict(patient) if patient else None,
            "cross_match": self._crossmatch_to_dict(cm) if cm else None,
            "transfusion_event": self._event_to_dict(event) if event else None,
            "storage_unit": self._storage_to_dict(storage) if storage else None,
            "storage_logs": logs,
        }

    def get_summary(self) -> Dict[str, int]:
        """获取数据集统计摘要。

        Returns:
            统计字典
        """
        return {
            "donors": len(self.donors),
            "bags": len(self.bags),
            "patients": len(self.patients),
            "cross_matches": len(self.cross_matches),
            "transfusion_events": len(self.transfusion_events),
            "storage_units": len(self.storage_units),
            "storage_logs": len(self.storage_logs),
        }


def random_days(min_days: int, max_days: int) -> int:
    """生成随机天数。"""
    import random
    return random.randint(min_days, max_days)
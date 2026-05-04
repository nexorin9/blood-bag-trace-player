"""Enumerations for blood bag trace system."""
from enum import Enum


class BagStatus(Enum):
    """血袋状态枚举。"""
    COLLECTED = "collected"  # 已采集
    PROCESSED = "processed"  # 已制备
    STORED = "stored"  # 储存中
    RESERVED = "reserved"  # 已预留（待配血）
    OUTBOUND = "outbound"  # 已出库（待输注）
    TRANSFUSED = "transfused"  # 已输注
    DISCARDED = "discarded"  # 已报废
    QUARANTINE = "quarantine"  # 隔离（待复检）


class ReactionSeverity(Enum):
    """输血反应严重程度枚举。"""
    MILD = "mild"  # 轻度：轻微发热或过敏
    MODERATE = "moderate"  # 中度：明显不适，需对症处理
    SEVERE = "severe"  # 严重：需立即停止输血
    LIFE_THREATENING = "life_threatening"  # 危及生命


class CrossMatchStatus(Enum):
    """配血结果状态枚举。"""
    COMPATIBLE = "compatible"  # 相合
    INCOMPATIBLE = "incompatible"  # 不相合
    INCOMPLETE = "incomplete"  # 未完成
    PENDING = "pending"  # 待检


class TransfusionOutcome(Enum):
    """输血结果枚举。"""
    CONTINUED = "continued"  # 继续输注
    COMPLETED = "completed"  # 完成输注
    STOPPED_EARLY = "stopped_early"  # 提前停止
    REACTION = "reaction"  # 发生反应
    DEATH = "death"  # 患者死亡（可能与输血相关）


class TemperatureUnit(Enum):
    """温度单位枚举。"""
    CELSIUS = "C"
    FAHRENHEIT = "F"


class StorageCondition(Enum):
    """储存条件枚举。"""
    REFRIGERATED = "refrigerated"  # 2-8°C 冷藏
    FROZEN = "frozen"  # -20°C 以下冷冻
    ROOM_TEMP = "room_temp"  # 室温（仅用于快速检测）
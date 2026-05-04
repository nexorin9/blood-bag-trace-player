"""Association models for blood bag trace system."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from .enums import CrossMatchStatus, TransfusionOutcome


@dataclass
class BagDonorRelation:
    """血袋与献血者关系。

    记录血袋由哪位献血者捐献，建立血袋与献血者的关联。
    """
    bag_id: str
    donor_id: str
    collected_at: datetime
    relation_type: str = "donated"  # donated, autotransfusion, directed

    def __hash__(self):
        return hash((self.bag_id, self.donor_id))


@dataclass
class PatientBagRelation:
    """患者与血袋关系（输血申请）。

    记录患者申请使用某血袋的关联信息，含申请科室、申请医生、开票时间。
    """
    bag_id: str
    patient_id: str
    applied_at: datetime
    applied_by: str  # 申请医生
    dept: str  # 科室
    diagnosis: Optional[str] = None

    def __hash__(self):
        return hash((self.bag_id, self.patient_id))


@dataclass
class CrossMatchResult:
    """配血结果。

    记录配血试验的结果，包括配血方式、结果、时间、操作者。
    配血是输血前的重要步骤，确保供血者与受血者血型兼容。
    """
    result_id: str
    bag_id: str
    patient_id: str
    cross_match_at: datetime
    method: str  # 盐水法, 酶法, 抗人球法, 凝聚胺法
    status: CrossMatchStatus
    operator: str
    notes: Optional[str] = None

    def is_compatible(self) -> bool:
        """是否配血合格。"""
        return self.status == CrossMatchStatus.COMPATIBLE

    def is_incomplete(self) -> bool:
        """是否配血未完成。"""
        return self.status == CrossMatchStatus.INCOMPLETE


@dataclass
class TransfusionReaction:
    """输血反应记录。

    记录患者在输血过程中或输血后的不良反应。
    反应类型包括：发热、过敏、溶血、细菌污染等。
    严重反应需立即停止输血并上报。
    """
    reaction_id: str
    event_id: str  # 关联的输血事件ID
    reaction_at: datetime
    severity: str  # mild, moderate, severe, life_threatening
    symptoms: list[str] = field(default_factory=list)  # 症状列表
    handled: bool = False  # 是否已处理
    handled_at: Optional[datetime] = None
    handler: Optional[str] = None
    outcome: TransfusionOutcome = TransfusionOutcome.CONTINUED
    notes: Optional[str] = None

    # 常见输血反应症状
    FEVER = "发热"
    CHILLS = "寒战"
    RASH = "皮疹"
    PRURITUS = "瘙痒"
    DYSPNEA = "呼吸困难"
    HYPOTENSION = "低血压"
    HEMOLYSIS = "溶血反应"
    BACK_PAIN = "腰背痛"

    def add_symptom(self, symptom: str):
        """添加症状。"""
        if symptom not in self.symptoms:
            self.symptoms.append(symptom)

    def mark_handled(self, handler: str):
        """标记为已处理。"""
        self.handled = True
        self.handled_at = datetime.now()
        self.handler = handler

    def is_severe(self) -> bool:
        """是否为严重反应。"""
        return self.severity in ["severe", "life_threatening"]
"""查询接口层模块。

提供结构化的查询结果封装和血袋轨迹追踪功能。
"""
from query.interfaces import (
    QueryResult,
    AnomalyResult,
    TraceNode,
    BagTraceResult,
    PatientHistoryResult,
)
from query.bag_tracer import BagTracer

__all__ = [
    "QueryResult",
    "AnomalyResult",
    "TraceNode",
    "BagTraceResult",
    "PatientHistoryResult",
    "BagTracer",
]
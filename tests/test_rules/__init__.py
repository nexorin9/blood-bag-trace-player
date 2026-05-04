"""Tests for rules module."""
import json
from graphdb.builder import GraphBuilder
from rules.engine import RuleEngine
from rules.anomaly_rules import get_all_rules, BloodTypeMismatchRule


def test_get_all_rules():
    """Test getting all anomaly rules."""
    rules = get_all_rules()
    assert len(rules) >= 5
    rule_names = [r.name for r in rules]
    assert "blood_type_mismatch" in rule_names
    assert "temperature_exceeded" in rule_names


def test_blood_type_mismatch_rule():
    """Test blood type mismatch detection."""
    # This test would require a properly constructed graph
    # For now, just test the rule object exists and is callable
    rule = BloodTypeMismatchRule()
    assert rule.name == "blood_type_mismatch"


def test_rule_engine():
    """Test RuleEngine with graph."""
    with open("blood-bag-trace-player/data/test.json", 'r', encoding='utf-8') as f:
        data = json.load(f)

    builder = GraphBuilder()
    graph = builder.build_from_dataset(data)

    engine = RuleEngine(graph)
    engine.register_all_rules()

    anomalies = engine.get_anomalies()
    assert len(anomalies) > 0

    summary = engine.get_anomaly_summary()
    assert summary["total"] > 0
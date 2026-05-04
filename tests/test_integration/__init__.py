"""Integration tests for full data flow."""
import json
from graphdb.builder import GraphBuilder
from query.bag_tracer import BagTracer
from rules.engine import RuleEngine


def test_full_flow():
    """Test complete data flow from dataset to query results."""
    # Load data
    with open("blood-bag-trace-player/data/test.json", 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Build graph
    builder = GraphBuilder()
    graph = builder.build_from_dataset(data)
    assert graph.node_count() > 0

    # Create tracer
    tracer = BagTracer(graph)

    # Query a bag trace
    bag_id = data['bags'][0]['bag_id']
    result = tracer.query_bag_full_trace(bag_id)
    assert result.get_node_count() > 0

    # Query patient history
    patient_id = data['patients'][0]['patient_id']
    hist = tracer.query_patient_history(patient_id)
    assert hist.get_transfusion_count() >= 0

    # Query anomalies
    all_anomalies = tracer.query_all_anomalies()
    assert len(all_anomalies) > 0


def test_data_consistency():
    """Test data consistency between original and loaded."""
    with open("blood-bag-trace-player/data/test.json", 'r', encoding='utf-8') as f:
        original_data = json.load(f)

    builder = GraphBuilder()
    graph = builder.build_from_dataset(original_data)

    # Verify node counts match
    bag_count = len([n for n in graph.nodes.values() if n.type == "blood_bag"])
    assert bag_count == len(original_data["bags"])
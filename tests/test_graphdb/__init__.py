"""Tests for graphdb module."""
import json
from graphdb.graph import Graph
from graphdb.node import Node
from graphdb.edge import Edge
from graphdb.builder import GraphBuilder


def test_node():
    """Test Node class."""
    node = Node(
        id="BAG-001",
        type="blood_bag",
        data={"bag_id": "BAG-001"},
        metadata={"created_at": "2026-01-01"}
    )
    assert node.id == "BAG-001"
    assert node.type == "blood_bag"


def test_edge():
    """Test Edge class."""
    edge = Edge(
        from_node="BAG-001",
        to_node="DONOR-001",
        relation_type="donated_by",
        weight=1.0,
        metadata={}
    )
    assert edge.from_node == "BAG-001"
    assert edge.to_node == "DONOR-001"
    assert edge.relation_type == "donated_by"


def test_graph():
    """Test Graph class."""
    graph = Graph()
    node = Node(id="BAG-001", type="blood_bag", data={})
    graph.add_node(node)
    assert graph.node_count() == 1
    assert graph.get_node("BAG-001") == node


def test_graph_builder():
    """Test GraphBuilder from dataset."""
    with open("blood-bag-trace-player/data/test.json", 'r', encoding='utf-8') as f:
        data = json.load(f)

    builder = GraphBuilder()
    graph = builder.build_from_dataset(data)

    assert graph.node_count() > 0
    assert graph.edge_count() > 0
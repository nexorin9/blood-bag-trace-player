"""Tests for models module."""
from models.blood_bag import BloodBag
from models.donor import Donor
from models.transfusion_event import TransfusionEvent


def test_blood_bag():
    """Test BloodBag model."""
    bag = BloodBag(
        bag_id="BAG-001",
        donor_id="DONOR-001",
        abo="A",
        rh="+",
        collected_at="2026-01-01T10:00:00",
        expires_at="2026-01-35T10:00:00",
        storage_unit="U-001",
        status="stored"
    )
    assert bag.bag_id == "BAG-001"
    assert bag.abo == "A"
    assert bag.rh == "+"


def test_donor():
    """Test Donor model."""
    donor = Donor(
        donor_id="DONOR-001",
        name="张三",
        abo="O",
        rh="+",
        collected_at="2026-01-01T10:00:00",
        blood_type_code="O+"
    )
    assert donor.donor_id == "DONOR-001"
    assert donor.name == "张三"


def test_transfusion_event():
    """Test TransfusionEvent model."""
    event = TransfusionEvent(
        event_id="EVENT-001",
        bag_id="BAG-001",
        patient_id="PAT-001",
        start_time="2026-01-01T10:00:00",
        end_time="2026-01-01T12:00:00",
        flow_rate="100",
        reaction_record=None,
        nurse_id="NURSE-001"
    )
    assert event.event_id == "EVENT-001"
    assert event.bag_id == "BAG-001"
    assert event.reaction_record is None
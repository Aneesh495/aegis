"""Regression tests for the keeper's off-chain oracle health checks."""

from daemon.keeper.oracle_relayer import OracleRelayer


def test_agreeing_feeds_are_healthy():
    status = OracleRelayer(max_divergence_ratio=0.03).check_feed("ETH", 3000.0, 3010.0, 3005.0)
    assert not status.is_divergent
    assert abs(status.relative_divergence - 10.0 / 3000.0) < 1e-12


def test_dislocated_feeds_are_flagged():
    status = OracleRelayer(max_divergence_ratio=0.03).check_feed("ETH", 3000.0, 3200.0, 3005.0)
    assert status.is_divergent


def test_zero_primary_price_is_flagged():
    status = OracleRelayer().check_feed("ETH", 0.0, 3000.0, 3005.0)
    assert status.is_divergent


def test_zero_secondary_price_is_flagged():
    status = OracleRelayer().check_feed("ETH", 3000.0, 0.0, 3005.0)
    assert status.is_divergent


def test_negative_price_is_flagged():
    status = OracleRelayer().check_feed("ETH", -1.0, -1.0, 3005.0)
    assert status.is_divergent

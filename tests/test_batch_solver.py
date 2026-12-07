"""Regression tests for the off-chain batch auction solver used by the keeper daemon."""

from daemon.keeper.batch_matcher import BatchAuctionSolver, LimitOrder


def _order(oid, is_buy, price, amount):
    return LimitOrder(order_id=oid, trader=f"0x{oid}", is_buy=is_buy, limit_price=price, amount=amount)


def test_two_way_tie_clears_at_midpoint():
    orders = [
        _order(1, True, 3100.0, 2.0),
        _order(2, False, 2900.0, 2.0),
        _order(3, True, 3050.0, 1.0),
        _order(4, False, 2950.0, 1.0),
    ]
    res = BatchAuctionSolver().solve_clearing_price(orders)
    assert res is not None
    assert res.matched_volume == 3.0
    assert res.clearing_price == 3000.0


def test_three_way_tie_clears_at_midpoint_of_range():
    # 100, 101 and 104 all clear 10 units. The fair price is the midpoint of
    # [100, 104], not a running average biased toward the last candidate.
    orders = [
        _order(1, True, 104.0, 10.0),
        _order(2, True, 101.0, 1.0),
        _order(3, False, 100.0, 10.0),
    ]
    res = BatchAuctionSolver().solve_clearing_price(orders)
    assert res is not None
    assert res.matched_volume == 10.0
    assert res.clearing_price == 102.0
    assert sum(amt for _, _, amt in res.matched_pairs) == res.matched_volume


def test_no_cross_returns_none():
    orders = [_order(1, True, 99.0, 1.0), _order(2, False, 101.0, 1.0)]
    assert BatchAuctionSolver().solve_clearing_price(orders) is None

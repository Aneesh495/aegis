from daemon.config import DaemonConfig
from daemon.keeper.liquidator import DutchAuctionLiquidator

WAD = 10**18


def _evaluate(liq, **overrides):
    args = {
        "auction_id": 1,
        "account": "0xabc",
        "debt_asset": "USDC",
        "collateral_asset": "WETH",
        "debt_amount": 10_000 * 10**6,
        "current_penalty_wad": WAD // 20,  # 5%
        "debt_price_usd": 1.0,
        "collateral_price_usd": 3000.0,
        "debt_decimals": 6,
        "collateral_decimals": 18,
        "estimated_gas_gwei": 30.0,
    }
    args.update(overrides)
    return liq.evaluate_auction(**args)


def test_gas_cost_uses_supplied_eth_price():
    liq = DutchAuctionLiquidator(DaemonConfig())
    cheap = _evaluate(liq, eth_price_usd=1000.0)
    dear = _evaluate(liq, eth_price_usd=4000.0)
    gas_eth = 180_000 * 30.0 * 1e-9
    assert abs(cheap.estimated_gas_cost_usd - gas_eth * 1000.0) < 1e-9
    assert abs(dear.estimated_gas_cost_usd - gas_eth * 4000.0) < 1e-9


def test_gas_cost_defaults_to_configured_eth_price():
    liq = DutchAuctionLiquidator(DaemonConfig(eth_price_usd=2000.0))
    opp = _evaluate(liq)
    assert abs(opp.estimated_gas_cost_usd - 180_000 * 30.0 * 1e-9 * 2000.0) < 1e-9


def test_gas_above_configured_cap_is_not_profitable():
    liq = DutchAuctionLiquidator(DaemonConfig(max_gas_price_gwei=100.0))
    assert _evaluate(liq, estimated_gas_gwei=50.0).is_profitable
    assert not _evaluate(liq, estimated_gas_gwei=120.0).is_profitable


def test_dead_price_feed_is_never_profitable():
    liq = DutchAuctionLiquidator(DaemonConfig())
    for field in ("collateral_price_usd", "debt_price_usd"):
        for bad in (0.0, -1.0):
            opp = _evaluate(liq, **{field: bad})
            assert not opp.is_profitable
            assert opp.collateral_expected == 0

# Financial formulas and conventions

## Currency conversion

For an amount in currency A and a quoted rate R units of B per A:

`amount_B = amount_A × R(A/B)`

## Position market value

`market_value = quantity × current_unit_price`

## Portfolio allocation

`allocation_i = market_value_i / sum(market_values) × 100`

All position values are converted into the selected reporting currency first.

## Unrealized profit and loss

When per-unit cost basis is recorded:

`unrealized_pnl = (current_price - cost_basis) × quantity`

Fees, taxes, slippage, and realized transactions are not modeled in this MVP.

## Risk/reward scenario

`risk_per_unit = abs(entry - stop)`

`reward_per_unit = abs(target - entry)`

`risk_reward_ratio = reward_per_unit / risk_per_unit`

This is a scenario comparison, not a probability of success, expected return, or recommendation.

# Design Document: `accounts.py` — Trading Simulation Account Management System

---

## Overview

This module implements a simple account management system for a trading simulation platform. It is self-contained in a single Python file named `accounts.py`. It includes a test implementation of `get_share_price()`, a `Transaction` data class for recording history, and an `Account` class that manages user funds, share holdings, and reporting.

---

## Module-Level Function

### `get_share_price(symbol: str) -> float`

**Description:**
Returns the current price of a share for a given stock symbol. This is a test implementation that returns fixed prices for a known set of symbols.

**Parameters:**
- `symbol` (`str`): The stock ticker symbol (e.g., `"AAPL"`, `"TSLA"`, `"GOOGL"`).

**Returns:**
- `float`: The current price of the share.

**Raises:**
- `ValueError`: If the symbol is not recognised.

**Test Implementation — Fixed Prices:**
| Symbol | Price |
|--------|-------|
| AAPL   | 195.00 |
| TSLA   | 245.00 |
| GOOGL  | 175.00 |

**Example:**
```python
price = get_share_price("AAPL")  # returns 195.00
```

---

## Data Class: `Transaction`

**Description:**
A lightweight data class (using Python's `dataclasses.dataclass`) used to record a single transaction event in the account's history. Each transaction is immutable once created.

### Fields

| Field | Type | Description |
|---|---|---|
| `transaction_type` | `str` | Type of transaction: `"DEPOSIT"`, `"WITHDRAWAL"`, `"BUY"`, `"SELL"` |
| `amount` | `float` | The cash value involved in the transaction (positive for deposits/sells, negative for withdrawals/buys) |
| `symbol` | `Optional[str]` | Stock ticker symbol; `None` for cash-only transactions |
| `quantity` | `Optional[int]` | Number of shares bought or sold; `None` for cash-only transactions |
| `price_per_share` | `Optional[float]` | Share price at time of transaction; `None` for cash-only transactions |
| `timestamp` | `datetime` | The date and time the transaction was recorded (auto-set to `datetime.now()` at creation) |

---

## Main Class: `Account`

**Description:**
Represents a single user's trading account. Manages cash balance, share holdings, transaction history, and portfolio valuation. Uses `get_share_price()` to fetch current prices when needed.

---

### Constructor

#### `__init__(self, owner: str, initial_deposit: float = 0.0) -> None`

**Description:**
Initialises a new account for the given owner. If an `initial_deposit` is provided and greater than zero, it is automatically recorded as the first `DEPOSIT` transaction.

**Parameters:**
- `owner` (`str`): The name or identifier for the account owner.
- `initial_deposit` (`float`, optional): An optional starting cash balance. Defaults to `0.0`.

**Raises:**
- `ValueError`: If `initial_deposit` is negative.

**Internal State Initialised:**
- `self.owner` (`str`): The account owner's name.
- `self._balance` (`float`): Current cash balance.
- `self._initial_deposit` (`float`): Records the total amount ever deposited (used for P&L calculation).
- `self._holdings` (`dict[str, int]`): Maps stock symbol to quantity of shares held. E.g., `{"AAPL": 10}`.
- `self._transactions` (`list[Transaction]`): Ordered list of all transactions.

---

### Cash Management Methods

#### `deposit(self, amount: float) -> float`

**Description:**
Deposits a specified amount of cash into the account. Records a `DEPOSIT` transaction and increases the cash balance.

**Parameters:**
- `amount` (`float`): The amount to deposit. Must be greater than zero.

**Returns:**
- `float`: The updated cash balance after deposit.

**Raises:**
- `ValueError`: If `amount` is less than or equal to zero.

**Side Effects:**
- Increases `self._balance` by `amount`.
- Increases `self._initial_deposit` by `amount`.
- Appends a `Transaction` of type `"DEPOSIT"` to `self._transactions`.

---

#### `withdraw(self, amount: float) -> float`

**Description:**
Withdraws a specified amount of cash from the account. Validates that the withdrawal will not result in a negative balance.

**Parameters:**
- `amount` (`float`): The amount to withdraw. Must be greater than zero.

**Returns:**
- `float`: The updated cash balance after withdrawal.

**Raises:**
- `ValueError`: If `amount` is less than or equal to zero.
- `ValueError`: If `amount` exceeds the current cash balance (would result in a negative balance).

**Side Effects:**
- Decreases `self._balance` by `amount`.
- Appends a `Transaction` of type `"WITHDRAWAL"` to `self._transactions`.

---

### Share Trading Methods

#### `buy(self, symbol: str, quantity: int) -> float`

**Description:**
Records the purchase of a given quantity of shares for the specified symbol. Fetches the current price using `get_share_price()`, calculates the total cost, validates the account has sufficient funds, and updates the balance and holdings.

**Parameters:**
- `symbol` (`str`): The stock ticker symbol to buy (e.g., `"AAPL"`).
- `quantity` (`int`): The number of shares to buy. Must be greater than zero.

**Returns:**
- `float`: The updated cash balance after the purchase.

**Raises:**
- `ValueError`: If `quantity` is less than or equal to zero.
- `ValueError`: If the total cost of the shares exceeds the current cash balance (insufficient funds).
- `ValueError`: If `symbol` is not recognised by `get_share_price()`.

**Side Effects:**
- Calls `get_share_price(symbol)` to retrieve the current price.
- Decreases `self._balance` by `quantity * price_per_share`.
- Increases `self._holdings[symbol]` by `quantity` (initialises to `0` if not present).
- Appends a `Transaction` of type `"BUY"` with full share details to `self._transactions`.

---

#### `sell(self, symbol: str, quantity: int) -> float`

**Description:**
Records the sale of a given quantity of shares for the specified symbol. Fetches the current price using `get_share_price()`, validates the account holds sufficient shares, and updates the balance and holdings.

**Parameters:**
- `symbol` (`str`): The stock ticker symbol to sell (e.g., `"TSLA"`).
- `quantity` (`int`): The number of shares to sell. Must be greater than zero.

**Returns:**
- `float`: The updated cash balance after the sale.

**Raises:**
- `ValueError`: If `quantity` is less than or equal to zero.
- `ValueError`: If the user does not hold enough shares of `symbol` to sell the requested quantity.
- `ValueError`: If `symbol` is not recognised by `get_share_price()`.

**Side Effects:**
- Calls `get_share_price(symbol)` to retrieve the current price.
- Increases `self._balance` by `quantity * price_per_share`.
- Decreases `self._holdings[symbol]` by `quantity`. If the holding reaches `0`, the symbol is removed from `self._holdings`.
- Appends a `Transaction` of type `"SELL"` with full share details to `self._transactions`.

---

### Portfolio Valuation Methods

#### `get_balance(self) -> float`

**Description:**
Returns the current cash balance of the account (not including the value of any share holdings).

**Returns:**
- `float`: The current cash balance.

---

#### `get_holdings(self) -> dict[str, int]`

**Description:**
Returns a snapshot of the user's current share holdings as a dictionary mapping each symbol to the quantity held.

**Returns:**
- `dict[str, int]`: A copy of the current holdings dictionary. Returns an empty dict if no shares are held.

**Note:** Returns a copy to prevent external mutation of internal state.

---

#### `get_portfolio_value(self) -> float`

**Description:**
Calculates and returns the total value of the user's portfolio. This includes the current cash balance plus the current market value of all held shares (calculated using `get_share_price()`).

**Returns:**
- `float`: Total portfolio value = `cash balance + sum(get_share_price(symbol) * quantity for each holding)`.

**Raises:**
- `ValueError`: If any held symbol is no longer recognised by `get_share_price()`.

---

#### `get_profit_or_loss(self) -> float`

**Description:**
Calculates and returns the profit or loss of the account relative to total funds deposited. 

**Formula:**
```
profit_or_loss = get_portfolio_value() - total_deposited
```
where `total_deposited` is tracked via `self._initial_deposit` (sum of all deposits ever made).

**Returns:**
- `float`: A positive value represents profit; a negative value represents a loss.

---

### Reporting Methods

#### `get_transaction_history(self) -> list[Transaction]`

**Description:**
Returns the full ordered list of all transactions that have been recorded on the account, from oldest to most recent.

**Returns:**
- `list[Transaction]`: A copy of the internal transactions list, ordered chronologically. Returns an empty list if no transactions have been made.

**Note:** Returns a copy to prevent external mutation of internal state.

---

#### `get_summary(self) -> dict`

**Description:**
Returns a high-level summary of the account's current state as a dictionary, suitable for display or serialisation.

**Returns:**
- `dict` with the following keys:

| Key | Type | Description |
|---|---|---|
| `"owner"` | `str` | The account owner's name |
| `"cash_balance"` | `float` | Current cash balance |
| `"holdings"` | `dict[str, int]` | Current share holdings |
| `"portfolio_value"` | `float` | Total portfolio value (cash + shares) |
| `"total_deposited"` | `float` | Cumulative deposits made |
| `"profit_or_loss"` | `float` | Current profit or loss |
| `"transaction_count"` | `int` | Total number of transactions recorded |

---

## Error Handling Summary

| Scenario | Exception | Method(s) |
|---|---|---|
| Negative or zero deposit | `ValueError` | `__init__`, `deposit` |
| Negative or zero withdrawal | `ValueError` | `withdraw` |
| Withdrawal exceeds balance | `ValueError` | `withdraw` |
| Zero or negative share quantity | `ValueError` | `buy`, `sell` |
| Insufficient funds to buy | `ValueError` | `buy` |
| Insufficient holdings to sell | `ValueError` | `sell` |
| Unrecognised stock symbol | `ValueError` | `buy`, `sell`, `get_share_price` |

---

## Module Structure Summary

```
accounts.py
│
├── get_share_price(symbol: str) -> float
│
├── @dataclass Transaction
│   ├── transaction_type: str
│   ├── amount: float
│   ├── symbol: Optional[str]
│   ├── quantity: Optional[int]
│   ├── price_per_share: Optional[float]
│   └── timestamp: datetime
│
└── class Account
    ├── __init__(owner, initial_deposit)
    ├── deposit(amount) -> float
    ├── withdraw(amount) -> float
    ├── buy(symbol, quantity) -> float
    ├── sell(symbol, quantity) -> float
    ├── get_balance() -> float
    ├── get_holdings() -> dict[str, int]
    ├── get_portfolio_value() -> float
    ├── get_profit_or_loss() -> float
    ├── get_transaction_history() -> list[Transaction]
    └── get_summary() -> dict
```
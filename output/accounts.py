from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


# Module-level function to get share prices
def get_share_price(symbol: str) -> float:
    """
    Returns the current price of a share for a given stock symbol.
    Test implementation with fixed prices for known symbols.
    
    Parameters:
        symbol (str): The stock ticker symbol.
    
    Returns:
        float: The current price of the share.
    
    Raises:
        ValueError: If the symbol is not recognised.
    """
    prices = {
        "AAPL": 195.00,
        "TSLA": 245.00,
        "GOOGL": 175.00,
    }
    
    if symbol not in prices:
        raise ValueError(f"Unrecognised stock symbol: '{symbol}'")
    
    return prices[symbol]


@dataclass
class Transaction:
    """
    A data class representing a single transaction event in the account's history.
    """
    transaction_type: str
    amount: float
    symbol: Optional[str] = None
    quantity: Optional[int] = None
    price_per_share: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.now)


class Account:
    """
    Represents a single user's trading account.
    Manages cash balance, share holdings, transaction history, and portfolio valuation.
    """

    def __init__(self, owner: str, initial_deposit: float = 0.0) -> None:
        """
        Initialises a new account for the given owner.
        
        Parameters:
            owner (str): The name or identifier for the account owner.
            initial_deposit (float, optional): An optional starting cash balance. Defaults to 0.0.
        
        Raises:
            ValueError: If initial_deposit is negative.
        """
        if initial_deposit < 0:
            raise ValueError("Initial deposit cannot be negative.")
        
        self.owner = owner
        self._balance = 0.0
        self._initial_deposit = 0.0
        self._holdings: dict[str, int] = {}
        self._transactions: list[Transaction] = []
        
        if initial_deposit > 0:
            self._balance = initial_deposit
            self._initial_deposit = initial_deposit
            self._transactions.append(Transaction(
                transaction_type="DEPOSIT",
                amount=initial_deposit,
                symbol=None,
                quantity=None,
                price_per_share=None
            ))

    def deposit(self, amount: float) -> float:
        """
        Deposits a specified amount of cash into the account.
        
        Parameters:
            amount (float): The amount to deposit. Must be greater than zero.
        
        Returns:
            float: The updated cash balance after deposit.
        
        Raises:
            ValueError: If amount is less than or equal to zero.
        """
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than zero.")
        
        self._balance += amount
        self._initial_deposit += amount
        self._transactions.append(Transaction(
            transaction_type="DEPOSIT",
            amount=amount,
            symbol=None,
            quantity=None,
            price_per_share=None
        ))
        
        return self._balance

    def withdraw(self, amount: float) -> float:
        """
        Withdraws a specified amount of cash from the account.
        
        Parameters:
            amount (float): The amount to withdraw. Must be greater than zero.
        
        Returns:
            float: The updated cash balance after withdrawal.
        
        Raises:
            ValueError: If amount is less than or equal to zero.
            ValueError: If amount exceeds the current cash balance.
        """
        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than zero.")
        
        if amount > self._balance:
            raise ValueError(
                f"Insufficient funds: cannot withdraw {amount:.2f}, "
                f"current balance is {self._balance:.2f}."
            )
        
        self._balance -= amount
        self._transactions.append(Transaction(
            transaction_type="WITHDRAWAL",
            amount=-amount,
            symbol=None,
            quantity=None,
            price_per_share=None
        ))
        
        return self._balance

    def buy(self, symbol: str, quantity: int) -> float:
        """
        Records the purchase of a given quantity of shares for the specified symbol.
        
        Parameters:
            symbol (str): The stock ticker symbol to buy.
            quantity (int): The number of shares to buy. Must be greater than zero.
        
        Returns:
            float: The updated cash balance after the purchase.
        
        Raises:
            ValueError: If quantity is less than or equal to zero.
            ValueError: If the total cost exceeds the current cash balance.
            ValueError: If symbol is not recognised by get_share_price().
        """
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")
        
        price_per_share = get_share_price(symbol)
        total_cost = quantity * price_per_share
        
        if total_cost > self._balance:
            raise ValueError(
                f"Insufficient funds: cannot buy {quantity} shares of {symbol} "
                f"at {price_per_share:.2f} each (total {total_cost:.2f}), "
                f"current balance is {self._balance:.2f}."
            )
        
        self._balance -= total_cost
        self._holdings[symbol] = self._holdings.get(symbol, 0) + quantity
        
        self._transactions.append(Transaction(
            transaction_type="BUY",
            amount=-total_cost,
            symbol=symbol,
            quantity=quantity,
            price_per_share=price_per_share
        ))
        
        return self._balance

    def sell(self, symbol: str, quantity: int) -> float:
        """
        Records the sale of a given quantity of shares for the specified symbol.
        
        Parameters:
            symbol (str): The stock ticker symbol to sell.
            quantity (int): The number of shares to sell. Must be greater than zero.
        
        Returns:
            float: The updated cash balance after the sale.
        
        Raises:
            ValueError: If quantity is less than or equal to zero.
            ValueError: If the user does not hold enough shares to sell the requested quantity.
            ValueError: If symbol is not recognised by get_share_price().
        """
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")
        
        current_holding = self._holdings.get(symbol, 0)
        if quantity > current_holding:
            raise ValueError(
                f"Insufficient holdings: cannot sell {quantity} shares of {symbol}, "
                f"currently holding {current_holding} shares."
            )
        
        price_per_share = get_share_price(symbol)
        total_proceeds = quantity * price_per_share
        
        self._balance += total_proceeds
        self._holdings[symbol] -= quantity
        
        if self._holdings[symbol] == 0:
            del self._holdings[symbol]
        
        self._transactions.append(Transaction(
            transaction_type="SELL",
            amount=total_proceeds,
            symbol=symbol,
            quantity=quantity,
            price_per_share=price_per_share
        ))
        
        return self._balance

    def get_balance(self) -> float:
        """
        Returns the current cash balance of the account.
        
        Returns:
            float: The current cash balance.
        """
        return self._balance

    def get_holdings(self) -> dict[str, int]:
        """
        Returns a snapshot of the user's current share holdings.
        
        Returns:
            dict[str, int]: A copy of the current holdings dictionary.
        """
        return dict(self._holdings)

    def get_portfolio_value(self) -> float:
        """
        Calculates and returns the total value of the user's portfolio.
        
        Returns:
            float: Total portfolio value = cash balance + market value of all holdings.
        
        Raises:
            ValueError: If any held symbol is no longer recognised by get_share_price().
        """
        portfolio_value = self._balance
        
        for symbol, quantity in self._holdings.items():
            price = get_share_price(symbol)
            portfolio_value += price * quantity
        
        return portfolio_value

    def get_profit_or_loss(self) -> float:
        """
        Calculates and returns the profit or loss relative to total funds deposited.
        
        Returns:
            float: A positive value represents profit; a negative value represents a loss.
        """
        return self.get_portfolio_value() - self._initial_deposit

    def get_transaction_history(self) -> list[Transaction]:
        """
        Returns the full ordered list of all transactions recorded on the account.
        
        Returns:
            list[Transaction]: A copy of the internal transactions list.
        """
        return list(self._transactions)

    def get_summary(self) -> dict:
        """
        Returns a high-level summary of the account's current state.
        
        Returns:
            dict: A dictionary containing key account metrics.
        """
        return {
            "owner": self.owner,
            "cash_balance": self._balance,
            "holdings": self.get_holdings(),
            "portfolio_value": self.get_portfolio_value(),
            "total_deposited": self._initial_deposit,
            "profit_or_loss": self.get_profit_or_loss(),
            "transaction_count": len(self._transactions),
        }
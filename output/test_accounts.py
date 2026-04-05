import pytest
from unittest.mock import patch
from datetime import datetime
from accounts import Account, Transaction, get_share_price


class TestGetSharePrice:
    def test_get_share_price_aapl(self):
        assert get_share_price("AAPL") == 195.00

    def test_get_share_price_tsla(self):
        assert get_share_price("TSLA") == 245.00

    def test_get_share_price_googl(self):
        assert get_share_price("GOOGL") == 175.00

    def test_get_share_price_unknown_symbol_raises_value_error(self):
        with pytest.raises(ValueError, match="Unrecognised stock symbol: 'XYZ'"):
            get_share_price("XYZ")

    def test_get_share_price_empty_string_raises_value_error(self):
        with pytest.raises(ValueError):
            get_share_price("")

    def test_get_share_price_lowercase_raises_value_error(self):
        with pytest.raises(ValueError):
            get_share_price("aapl")


class TestTransaction:
    def test_transaction_creation_minimal(self):
        tx = Transaction(transaction_type="DEPOSIT", amount=100.0)
        assert tx.transaction_type == "DEPOSIT"
        assert tx.amount == 100.0
        assert tx.symbol is None
        assert tx.quantity is None
        assert tx.price_per_share is None
        assert isinstance(tx.timestamp, datetime)

    def test_transaction_creation_full(self):
        tx = Transaction(
            transaction_type="BUY",
            amount=-195.0,
            symbol="AAPL",
            quantity=1,
            price_per_share=195.0
        )
        assert tx.transaction_type == "BUY"
        assert tx.amount == -195.0
        assert tx.symbol == "AAPL"
        assert tx.quantity == 1
        assert tx.price_per_share == 195.0

    def test_transaction_timestamp_is_recent(self):
        before = datetime.now()
        tx = Transaction(transaction_type="DEPOSIT", amount=50.0)
        after = datetime.now()
        assert before <= tx.timestamp <= after


class TestAccountInit:
    def test_init_default_balance(self):
        account = Account("Alice")
        assert account.get_balance() == 0.0

    def test_init_with_initial_deposit(self):
        account = Account("Alice", initial_deposit=1000.0)
        assert account.get_balance() == 1000.0

    def test_init_owner_set_correctly(self):
        account = Account("Bob")
        assert account.owner == "Bob"

    def test_init_negative_deposit_raises_value_error(self):
        with pytest.raises(ValueError, match="Initial deposit cannot be negative"):
            Account("Alice", initial_deposit=-100.0)

    def test_init_zero_deposit_no_transaction(self):
        account = Account("Alice", initial_deposit=0.0)
        assert len(account.get_transaction_history()) == 0

    def test_init_positive_deposit_records_transaction(self):
        account = Account("Alice", initial_deposit=500.0)
        history = account.get_transaction_history()
        assert len(history) == 1
        assert history[0].transaction_type == "DEPOSIT"
        assert history[0].amount == 500.0

    def test_init_empty_holdings(self):
        account = Account("Alice")
        assert account.get_holdings() == {}

    def test_init_empty_transaction_history(self):
        account = Account("Alice")
        assert account.get_transaction_history() == []


class TestAccountDeposit:
    def setup_method(self):
        self.account = Account("Alice")

    def test_deposit_increases_balance(self):
        self.account.deposit(200.0)
        assert self.account.get_balance() == 200.0

    def test_deposit_returns_updated_balance(self):
        result = self.account.deposit(300.0)
        assert result == 300.0

    def test_deposit_multiple_times(self):
        self.account.deposit(100.0)
        self.account.deposit(200.0)
        assert self.account.get_balance() == 300.0

    def test_deposit_zero_raises_value_error(self):
        with pytest.raises(ValueError, match="Deposit amount must be greater than zero"):
            self.account.deposit(0.0)

    def test_deposit_negative_raises_value_error(self):
        with pytest.raises(ValueError, match="Deposit amount must be greater than zero"):
            self.account.deposit(-50.0)

    def test_deposit_records_transaction(self):
        self.account.deposit(150.0)
        history = self.account.get_transaction_history()
        assert len(history) == 1
        assert history[0].transaction_type == "DEPOSIT"
        assert history[0].amount == 150.0

    def test_deposit_transaction_has_no_symbol(self):
        self.account.deposit(100.0)
        history = self.account.get_transaction_history()
        assert history[0].symbol is None

    def test_deposit_updates_initial_deposit_tracking(self):
        self.account.deposit(500.0)
        self.account.deposit(300.0)
        summary = self.account.get_summary()
        assert summary["total_deposited"] == 800.0


class TestAccountWithdraw:
    def setup_method(self):
        self.account = Account("Alice", initial_deposit=1000.0)

    def test_withdraw_decreases_balance(self):
        self.account.withdraw(200.0)
        assert self.account.get_balance() == 800.0

    def test_withdraw_returns_updated_balance(self):
        result = self.account.withdraw(300.0)
        assert result == 700.0

    def test_withdraw_zero_raises_value_error(self):
        with pytest.raises(ValueError, match="Withdrawal amount must be greater than zero"):
            self.account.withdraw(0.0)

    def test_withdraw_negative_raises_value_error(self):
        with pytest.raises(ValueError, match="Withdrawal amount must be greater than zero"):
            self.account.withdraw(-50.0)

    def test_withdraw_exceeds_balance_raises_value_error(self):
        with pytest.raises(ValueError, match="Insufficient funds"):
            self.account.withdraw(1500.0)

    def test_withdraw_exact_balance(self):
        result = self.account.withdraw(1000.0)
        assert result == 0.0

    def test_withdraw_records_transaction(self):
        self.account.withdraw(200.0)
        history = self.account.get_transaction_history()
        last_tx = history[-1]
        assert last_tx.transaction_type == "WITHDRAWAL"
        assert last_tx.amount == -200.0

    def test_withdraw_transaction_has_no_symbol(self):
        self.account.withdraw(100.0)
        history = self.account.get_transaction_history()
        last_tx = history[-1]
        assert last_tx.symbol is None

    def test_withdraw_multiple_times(self):
        self.account.withdraw(100.0)
        self.account.withdraw(200.0)
        assert self.account.get_balance() == 700.0


class TestAccountBuy:
    def setup_method(self):
        self.account = Account("Alice", initial_deposit=10000.0)

    def test_buy_decreases_balance(self):
        self.account.buy("AAPL", 10)
        expected_balance = 10000.0 - (10 * 195.0)
        assert self.account.get_balance() == pytest.approx(expected_balance)

    def test_buy_returns_updated_balance(self):
        result = self.account.buy("AAPL", 1)
        assert result == pytest.approx(10000.0 - 195.0)

    def test_buy_updates_holdings(self):
        self.account.buy("AAPL", 5)
        holdings = self.account.get_holdings()
        assert holdings["AAPL"] == 5

    def test_buy_accumulates_holdings(self):
        self.account.buy("AAPL", 3)
        self.account.buy("AAPL", 2)
        assert self.account.get_holdings()["AAPL"] == 5

    def test_buy_multiple_symbols(self):
        self.account.buy("AAPL", 2)
        self.account.buy("TSLA", 1)
        holdings = self.account.get_holdings()
        assert holdings["AAPL"] == 2
        assert holdings["TSLA"] == 1

    def test_buy_zero_quantity_raises_value_error(self):
        with pytest.raises(ValueError, match="Quantity must be greater than zero"):
            self.account.buy("AAPL", 0)

    def test_buy_negative_quantity_raises_value_error(self):
        with pytest.raises(ValueError, match="Quantity must be greater than zero"):
            self.account.buy("AAPL", -1)

    def test_buy_insufficient_funds_raises_value_error(self):
        with pytest.raises(ValueError, match="Insufficient funds"):
            self.account.buy("AAPL", 1000)

    def test_buy_unknown_symbol_raises_value_error(self):
        with pytest.raises(ValueError, match="Unrecognised stock symbol"):
            self.account.buy("INVALID", 1)

    def test_buy_records_transaction(self):
        self.account.buy("AAPL", 2)
        history = self.account.get_transaction_history()
        last_tx = history[-1]
        assert last_tx.transaction_type == "BUY"
        assert last_tx.symbol == "AAPL"
        assert last_tx.quantity == 2
        assert last_tx.price_per_share == 195.0
        assert last_tx.amount == pytest.approx(-390.0)

    def test_buy_tsla_records_correct_price(self):
        self.account.buy("TSLA", 1)
        history = self.account.get_transaction_history()
        last_tx = history[-1]
        assert last_tx.price_per_share == 245.0


class TestAccountSell:
    def setup_method(self):
        self.account = Account("Alice", initial_deposit=10000.0)
        self.account.buy("AAPL", 10)

    def test_sell_increases_balance(self):
        balance_before = self.account.get_balance()
        self.account.sell("AAPL", 5)
        expected_balance = balance_before + (5 * 195.0)
        assert self.account.get_balance() == pytest.approx(expected_balance)

    def test_sell_returns_updated_balance(self):
        balance_before = self.account.get_balance()
        result = self.account.sell("AAPL", 3)
        assert result == pytest.approx(balance_before + 3 * 195.0)

    def test_sell_decreases_holdings(self):
        self.account.sell("AAPL", 4)
        assert self.account.get_holdings()["AAPL"] == 6

    def test_sell_all_shares_removes_from_holdings(self):
        self.account.sell("AAPL", 10)
        holdings = self.account.get_holdings()
        assert "AAPL" not in holdings

    def test_sell_zero_quantity_raises_value_error(self):
        with pytest.raises(ValueError, match="Quantity must be greater than zero"):
            self.account.sell("AAPL", 0)

    def test_sell_negative_quantity_raises_value_error(self):
        with pytest.raises(ValueError, match="Quantity must be greater than zero"):
            self.account.sell("AAPL", -1)

    def test_sell_more_than_held_raises_value_error(self):
        with pytest.raises(ValueError, match="Insufficient holdings"):
            self.account.sell("AAPL", 20)

    def test_sell_symbol_not_held_raises_value_error(self):
        with pytest.raises(ValueError, match="Insufficient holdings"):
            self.account.sell("TSLA", 1)

    def test_sell_unknown_symbol_raises_value_error(self):
        with pytest.raises(ValueError):
            self.account.sell("INVALID", 1)

    def test_sell_records_transaction(self):
        self.account.sell("AAPL", 3)
        history = self.account.get_transaction_history()
        last_tx = history[-1]
        assert last_tx.transaction_type == "SELL"
        assert last_tx.symbol == "AAPL"
        assert last_tx.quantity == 3
        assert last_tx.price_per_share == 195.0
        assert last_tx.amount == pytest.approx(585.0)

    def test_sell_partial_shares(self):
        self.account.sell("AAPL", 5)
        assert self.account.get_holdings()["AAPL"] == 5


class TestAccountGetBalance:
    def test_get_balance_initial(self):
        account = Account("Alice")
        assert account.get_balance() == 0.0

    def test_get_balance_after_deposit(self):
        account = Account("Alice")
        account.deposit(500.0)
        assert account.get_balance() == 500.0

    def test_get_balance_after_withdrawal(self):
        account = Account("Alice", initial_deposit=1000.0)
        account.withdraw(300.0)
        assert account.get_balance() == 700.0


class TestAccountGetHoldings:
    def test_get_holdings_empty(self):
        account = Account("Alice")
        assert account.get_holdings() == {}

    def test_get_holdings_after_buy(self):
        account = Account("Alice", initial_deposit=5000.0)
        account.buy("AAPL", 2)
        holdings = account.get_holdings()
        assert holdings == {"AAPL": 2}

    def test_get_holdings_returns_copy(self):
        account = Account("Alice", initial_deposit=5000.0)
        account.buy("AAPL", 2)
        holdings = account.get_holdings()
        holdings["AAPL"] = 100
        assert account.get_holdings()["AAPL"] == 2

    def test_get_holdings_multiple_symbols(self):
        account = Account("Alice", initial_deposit=10000.0)
        account.buy("AAPL", 3)
        account.buy("TSLA", 2)
        holdings = account.get_holdings()
        assert holdings["AAPL"] == 3
        assert holdings["TSLA"] == 2


class TestAccountGetPortfolioValue:
    def test_portfolio_value_no_holdings(self):
        account = Account("Alice", initial_deposit=1000.0)
        assert account.get_portfolio_value() == pytest.approx(1000.0)

    def test_portfolio_value_with_holdings(self):
        account = Account("Alice", initial_deposit=10000.0)
        account.buy("AAPL", 5)
        expected = account.get_balance() + (5 * 195.0)
        assert account.get_portfolio_value() == pytest.approx(expected)

    def test_portfolio_value_multiple_holdings(self):
        account = Account("Alice", initial_deposit=10000.0)
        account.buy("AAPL", 2)
        account.buy("TSLA", 1)
        expected = account.get_balance() + (2 * 195.0) + (1 * 245.0)
        assert account.get_portfolio_value() == pytest
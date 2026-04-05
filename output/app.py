import gradio as gr
from accounts import Account, get_share_price

# Single global account
account = None

SYMBOLS = ["AAPL", "TSLA", "GOOGL"]


def create_account(owner, initial_deposit):
    global account
    try:
        account = Account(owner, float(initial_deposit))
        return f"Account created for '{owner}' with initial deposit ${float(initial_deposit):.2f}", get_status()
    except ValueError as e:
        return f"Error: {e}", ""


def deposit(amount):
    if account is None:
        return "No account exists. Please create one first.", ""
    try:
        balance = account.deposit(float(amount))
        return f"Deposited ${float(amount):.2f}. New balance: ${balance:.2f}", get_status()
    except ValueError as e:
        return f"Error: {e}", get_status()


def withdraw(amount):
    if account is None:
        return "No account exists. Please create one first.", ""
    try:
        balance = account.withdraw(float(amount))
        return f"Withdrew ${float(amount):.2f}. New balance: ${balance:.2f}", get_status()
    except ValueError as e:
        return f"Error: {e}", get_status()


def buy_shares(symbol, quantity):
    if account is None:
        return "No account exists. Please create one first.", ""
    try:
        balance = account.buy(symbol, int(quantity))
        price = get_share_price(symbol)
        return f"Bought {int(quantity)} shares of {symbol} at ${price:.2f} each. New balance: ${balance:.2f}", get_status()
    except ValueError as e:
        return f"Error: {e}", get_status()


def sell_shares(symbol, quantity):
    if account is None:
        return "No account exists. Please create one first.", ""
    try:
        balance = account.sell(symbol, int(quantity))
        price = get_share_price(symbol)
        return f"Sold {int(quantity)} shares of {symbol} at ${price:.2f} each. New balance: ${balance:.2f}", get_status()
    except ValueError as e:
        return f"Error: {e}", get_status()


def get_status():
    if account is None:
        return "No account created yet."
    summary = account.get_summary()
    holdings_str = ", ".join([f"{sym}: {qty}" for sym, qty in summary["holdings"].items()]) or "None"
    pnl = summary["profit_or_loss"]
    pnl_str = f"+${pnl:.2f}" if pnl >= 0 else f"-${abs(pnl):.2f}"
    return (
        f"Owner: {summary['owner']}\n"
        f"Cash Balance: ${summary['cash_balance']:.2f}\n"
        f"Holdings: {holdings_str}\n"
        f"Portfolio Value: ${summary['portfolio_value']:.2f}\n"
        f"Total Deposited: ${summary['total_deposited']:.2f}\n"
        f"Profit/Loss: {pnl_str}\n"
        f"Transactions: {summary['transaction_count']}"
    )


def get_transactions():
    if account is None:
        return "No account exists. Please create one first."
    history = account.get_transaction_history()
    if not history:
        return "No transactions yet."
    lines = []
    for t in history:
        ts = t.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        if t.transaction_type in ("DEPOSIT", "WITHDRAWAL"):
            lines.append(f"[{ts}] {t.transaction_type}: ${abs(t.amount):.2f}")
        else:
            lines.append(
                f"[{ts}] {t.transaction_type}: {t.quantity} x {t.symbol} @ ${t.price_per_share:.2f} (Total: ${abs(t.amount):.2f})"
            )
    return "\n".join(lines)


def get_prices():
    lines = []
    for sym in SYMBOLS:
        price = get_share_price(sym)
        lines.append(f"{sym}: ${price:.2f}")
    return "\n".join(lines)


with gr.Blocks(title="Trading Simulator") as demo:
    gr.Markdown("# 📈 Trading Simulation Account Manager")

    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("## Current Prices")
            prices_display = gr.Textbox(value=get_prices(), label="Share Prices", interactive=False, lines=3)

        with gr.Column(scale=2):
            gr.Markdown("## Account Status")
            status_display = gr.Textbox(value="No account created yet.", label="Account Summary", interactive=False, lines=7)

    gr.Markdown("---")

    with gr.Row():
        with gr.Column():
            gr.Markdown("### Create Account")
            owner_input = gr.Textbox(label="Owner Name", value="Alice")
            initial_deposit_input = gr.Number(label="Initial Deposit ($)", value=1000.0)
            create_btn = gr.Button("Create Account", variant="primary")

        with gr.Column():
            gr.Markdown("### Deposit / Withdraw")
            deposit_amount = gr.Number(label="Deposit Amount ($)", value=500.0)
            deposit_btn = gr.Button("Deposit")
            withdraw_amount = gr.Number(label="Withdraw Amount ($)", value=100.0)
            withdraw_btn = gr.Button("Withdraw")

        with gr.Column():
            gr.Markdown("### Buy / Sell Shares")
            trade_symbol = gr.Dropdown(choices=SYMBOLS, label="Symbol", value="AAPL")
            trade_quantity = gr.Number(label="Quantity", value=1, precision=0)
            buy_btn = gr.Button("Buy", variant="primary")
            sell_btn = gr.Button("Sell", variant="stop")

    message_display = gr.Textbox(label="Message", interactive=False)

    gr.Markdown("---")
    with gr.Row():
        with gr.Column():
            gr.Markdown("### Transaction History")
            tx_display = gr.Textbox(label="Transactions", interactive=False, lines=10)
            refresh_tx_btn = gr.Button("Refresh Transactions")

    # Wire up events
    create_btn.click(
        fn=create_account,
        inputs=[owner_input, initial_deposit_input],
        outputs=[message_display, status_display]
    )

    deposit_btn.click(
        fn=deposit,
        inputs=[deposit_amount],
        outputs=[message_display, status_display]
    )

    withdraw_btn.click(
        fn=withdraw,
        inputs=[withdraw_amount],
        outputs=[message_display, status_display]
    )

    buy_btn.click(
        fn=buy_shares,
        inputs=[trade_symbol, trade_quantity],
        outputs=[message_display, status_display]
    )

    sell_btn.click(
        fn=sell_shares,
        inputs=[trade_symbol, trade_quantity],
        outputs=[message_display, status_display]
    )

    refresh_tx_btn.click(
        fn=get_transactions,
        inputs=[],
        outputs=[tx_display]
    )

if __name__ == "__main__":
    demo.launch()
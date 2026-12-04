"""Fictional account service used only as a Hermes demo target."""


class AccountService:
    def __init__(self):
        self.accounts = {}

    def create_account(self, account_id: str, balance: float = 0.0):
        if account_id in self.accounts:
            raise ValueError("Account already exists")
        self.accounts[account_id] = balance
        return self.accounts[account_id]

    def get_balance(self, account_id: str):
        return self.accounts.get(account_id, 0.0)

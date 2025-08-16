class BankAccount:
    def __init__(self, account_number, name, balance=0):
        self.account_number = account_number
        self.name = name
        self.balance = balance

    def deposit(self, amount):
        if amount > 0:
            self.balance += amount
            return True, f"Deposited ₹{amount}"
        return False, "Deposit must be positive."

    def withdraw(self, amount):
        if amount > self.balance:
            return False, "Insufficient funds."
        self.balance -= amount
        return True, f"Withdrew ₹{amount}"

    def get_balance(self):
        return self.balance

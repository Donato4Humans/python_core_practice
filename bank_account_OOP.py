from datetime import datetime
from json import JSONDecodeError
from typing import List, Dict, TypedDict
import json
from functools import wraps
from decimal import Decimal

# Custom jsonEncoder to support Decimal into json
# class DecimalEncoder(json.JSONEncoder):
#     def default(self, obj):
#         if isinstance(obj, Decimal):
#             if not obj.is_finite():
#                 return None
#             return float(obj)
#         return super().default(obj)

# Custom Exceptions
class InsufficientFundsError(Exception):
    pass

class InvalidAmountError(Exception):
    pass

# Transaction Type
Transaction = TypedDict('Transaction', {
    'date': str,
    'type': str,
    'amount': float,
    'note': str
})

# Decorator
def log_transaction(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        info = f"\n[LOG: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ACTION: {func.__name__.upper()}\n ARGS: {args} \n KWARGS: {kwargs}"
        print(info)
        with open("log_transactions.txt", "a", encoding="utf-8") as file:
            file.write(info)

        result = func(*args, **kwargs)
        return result
    return wrapper

# MAIN CLASS
class BankAccount:
    total_accounts = 0

    def __init__(self, owner: str, initial_balance: str = "0.00"):
        self.__owner = owner
        self.__balance = Decimal(initial_balance)
        self.__transaction_history: List[Transaction] = []
        self.__filename: str = f"{self.__owner.lower()}_transactions.json"
        BankAccount.total_accounts += 1
        self._load_from_json()
        self.__dirty = False

    @property
    def balance(self) -> Decimal:
        return self.__balance

    @property
    def owner(self) -> str:
        return self.__owner

    def __add_transaction(self, trans_type: str, amount: Decimal, note: str):
        transaction: Transaction = {
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'type': trans_type,
            'amount': float(amount),
            'note': note
        }
        self.__transaction_history.append(transaction)

    def add_multiple_transactions(self, *transactions):
        transactions_listed = list(transactions)
        for transaction in transactions_listed :
            self.__add_transaction(transaction["type"], transaction["amount"], transaction["note"])

    @log_transaction
    def deposit(self, amount: str, note: str = "Deposit"):
        deposit_amount = Decimal(amount)
        if deposit_amount <= 0:
            raise InvalidAmountError("Deposit amount must be positive")

        self.__balance += deposit_amount
        self.__add_transaction("DEPOSIT", deposit_amount, note)
        self.__dirty = True

    @log_transaction
    def withdraw(self, amount: str, note: str = "Withdrawal"):
        withdraw_amount = Decimal(amount)
        if withdraw_amount <= 0:
            raise InvalidAmountError("Withdraw amount must be positive")
        if withdraw_amount > self.__balance:
            raise InsufficientFundsError("Insufficient Funds")

        self.__balance -= withdraw_amount
        self.__add_transaction("WITHDRAW", withdraw_amount, note)
        self.__dirty = True

    def get_transaction_history(self):
        for transaction in self.__transaction_history:
            yield transaction

    def save_to_json(self):
        if self.__dirty:
            with open(self.__filename, "w", encoding="utf-8") as f:
                json.dump(self.__transaction_history, f, indent=4, ensure_ascii=False)
            self.__dirty = False
            print("Account saved successfully!")

    def _load_from_json(self):
        try:
            with open(self.__filename, "r", encoding="utf-8") as f:
                self.__transaction_history = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.__transaction_history = []

    def __str__(self):
        return f"Owner: {self.__owner}\nBalance: {self.__balance}$"

    def __repr__(self):
        return f"BankAccount(owner={self.__owner}, balance={self.__balance}$)"

# ------------------------------------ATM UI
class ATM:
    def __init__(self):
        self.account = None

    def create_account(self):
        name = input("Enter account owner name: ")
        balance = input("Enter initial account balance: ")
        self.account = BankAccount(name, balance)
        print(f"Congratulations {name}, you have successfully created an account!")

    def deposit(self):
        if not self.account:
            print("No account loaded!")
            return

        amount = input("Enter deposit amount: ")
        try:
            self.account.deposit(amount)
        except InvalidAmountError as e:
            print(f"Error: {e}")

    def withdraw(self):
        if not self.account:
            print("No account loaded!")
            return

        amount = input("Enter withdrawal amount: ")
        try:
            self.account.withdraw(amount)
        except (InsufficientFundsError, InvalidAmountError) as e:
            print(f"Error: {e}")

    def check_balance(self):
        if self.account:
            print(f"Current balance is: {self.account.balance}$")
        else:
            print("No account loaded!")

    def get_transaction_history(self):
        if not self.account:
            print("No account loaded!")
            return
        print("\n=== Transaction History ===")
        for transaction in self.account.get_transaction_history():
            print(transaction)

    def save(self):
        if self.account:
            self.account.save_to_json()
        print("Goodbye!")

#---------------------------------- MAIN
def main():
    atm = ATM()
    atm.create_account()

    while True:
        print("\n1. Check Balance")
        print("2. Deposit")
        print("3. Withdraw")
        print("4. Show history")
        print("5. Exit")
        command = input("Choose an option: ").strip()

        match command:
            case "1":
                atm.check_balance()
            case "2":
                atm.deposit()
            case "3":
                atm.withdraw()
            case "4":
                atm.get_transaction_history()
            case "5":
                atm.save()
                print("Thank you for using our bank!")
                break
            case _:
                print("Invalid command")

if __name__ == "__main__":
    main()
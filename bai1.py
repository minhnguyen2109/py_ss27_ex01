import abc
from typing import Optional, List

class BaseAccount(abc.ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, name: str):
        if not self.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        self._account_number = account_number
        self._name = ""
        self.name = name
        self.__balance = 0.0

    @property
    def balance(self) -> float:
        return self.__balance

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str):
        self._name = value.strip().upper()

    @property
    def account_number(self) -> str:
        return self._account_number

    @abc.abstractmethod
    def deposit(self, amount: float) -> None:
        pass

    @abc.abstractmethod
    def withdraw(self, amount: float) -> None:
        pass

    def __add__(self, other: 'BaseAccount') -> float:
        if isinstance(other, BaseAccount):
            return self.balance + other.balance
        return NotImplemented

    def __lt__(self, other: 'BaseAccount') -> bool:
        if isinstance(other, BaseAccount):
            return self.balance < other.balance
        return NotImplemented

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name: str) -> None:
        cls.bank_name = new_name

    def _add_balance(self, amount: float) -> None:
        self._BaseAccount__balance += amount

    def __str__(self):
        return f"{self.account_number} ({self.name} - Số dư: {self.balance:,.0f} VND)"

class SavingsAccount(BaseAccount):
    def __init__(self, account_number: str, name: str, interest_rate: float):
        super().__init__(account_number, name)
        self.interest_rate = interest_rate

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")
        self._add_balance(amount)

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")
        fee = amount * 0.02
        total_debit = amount + fee
        if self.balance < total_debit:
            raise ValueError("Số dư không đủ để rút và thanh toán phí phạt.")
        self._add_balance(-total_debit)
        print(f"Rút tiền thành công!\nSố tiền rút: {amount:,.0f} VND\nPhí phạt rút trước hạn (2%): {fee:,.0f} VND")

    def apply_interest(self) -> None:
        interest = self.balance * self.interest_rate
        self._add_balance(interest)
        print(f"Tiền lãi nhận được: +{interest:,.0f} VND")

class CreditAccount(BaseAccount):
    def __init__(self, account_number: str, name: str, credit_limit: float):
        super().__init__(account_number, name)
        self.credit_limit = credit_limit

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")
        self._add_balance(amount)

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép.")
        self._add_balance(-amount)

class DigitalPremiumMixin:
    def cashback_reward(self, amount: float) -> float:
        if amount > 5_000_000:
            return amount * 0.01
        return 0.0

class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")
        super().deposit(amount)
        cashback = self.cashback_reward(amount)
        if cashback > 0:
            self._add_balance(cashback)
            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!")

class VNPayGateway:
    def execute_pay(self, account: BaseAccount, amount: float) -> None:
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")

class ViettelMoneyGateway:
    def execute_pay(self, account: BaseAccount, amount: float) -> None:
        print(f"[Hệ thống Viettel Money]: Xác thực tài khoản {account.account_number}...")
        account.withdraw(amount)
        print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")

def process_payment(payment_gateway, account: BaseAccount, amount: float) -> None:
    try:
        payment_gateway.execute_pay(account, amount)
        print("Xác thực thanh toán bằng Duck Typing thành công!")
    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")
    except ValueError as e:
        print(f"Lỗi giao dịch: {e}")

def main():
    accounts: List[BaseAccount] = []
    current_account: Optional[BaseAccount] = None

    def display_menu():
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")

    while True:
        display_menu()
        choice = input("Chọn chức năng (1-7): ").strip()

        match choice:
            case "1":
                print("--- CHỌN LOẠI TÀI KHOẢN ---")
                print("1. Savings Account (Tài khoản Tiết kiệm)")
                print("2. Credit Account (Tài khoản Tín dụng)")
                print("3. Hybrid Account (Tài khoản Đa năng)")
                acc_type = input("Chọn loại tài khoản (1-3): ").strip()
                if acc_type not in ("1", "2", "3"):
                    print("Lựa chọn không hợp lệ.")
                    continue

                acc_number = input("Nhập số tài khoản 10 chữ số: ").strip()
                if not BaseAccount.validate_account_number(acc_number):
                    print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                    continue

                name = input("Nhập tên chủ tài khoản: ").strip()

                try:
                    match acc_type:
                        case "1":
                            interest = float(input("Nhập lãi suất năm (ví dụ 0.05): ").strip())
                            new_acc = SavingsAccount(acc_number, name, interest)
                        case "2":
                            limit = float(input("Nhập hạn mức tín dụng (VND): ").strip())
                            new_acc = CreditAccount(acc_number, name, limit)
                        case "3":
                            interest = float(input("Nhập lãi suất năm (ví dụ 0.05): ").strip())
                            new_acc = HybridAccount(acc_number, name, interest)
                except ValueError as e:
                    print(f"Lỗi: {e}")
                    continue

                accounts.append(new_acc)
                current_account = new_acc
                print(f"Mở tài khoản {new_acc.__class__.__name__} thành công!")
                print(f"Chủ tài khoản: {new_acc.name}")
                print(f"Số tài khoản: {new_acc.account_number}")

            case "2":
                if current_account is None:
                    print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                    continue
                print("--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
                acc = current_account
                print(f"Loại tài khoản: {acc.__class__.__name__}")
                print(f"Ngân hàng: {acc.bank_name}")
                print(f"Số tài khoản: {acc.account_number}")
                print(f"Chủ tài khoản: {acc.name}")
                print(f"Số dư: {acc.balance:,.0f} VND")
                if hasattr(acc, "interest_rate"):
                    print(f"Lãi suất: {acc.interest_rate*100:.1f}% / năm")
                if hasattr(acc, "credit_limit"):
                    print(f"Hạn mức tín dụng: {acc.credit_limit:,.0f} VND")
                print("\n--- MRO (Method Resolution Order) ---")
                for cls in acc.__class__.__mro__:
                    print(cls.__name__)

            case "3":
                if current_account is None:
                    print("Hệ thống chưa có thông tin tài khoản.")
                    continue
                print("--- GIAO DỊCH NẠP / RÚT TIỀN ---")
                print("1. Nạp tiền")
                print("2. Rút tiền")
                trans = input("Chọn giao dịch (1-2): ").strip()
                if trans not in ("1", "2"):
                    print("Lựa chọn không hợp lệ.")
                    continue
                try:
                    amount_str = input("Nhập số tiền: ").strip().replace(",", "")
                    amount = float(amount_str)
                except ValueError:
                    print("Số tiền không hợp lệ.")
                    continue

                try:
                    match trans:
                        case "1":
                            current_account.deposit(amount)
                            print(f"Nạp tiền thành công! Số dư mới: {current_account.balance:,.0f} VND")
                        case "2":
                            current_account.withdraw(amount)
                            print(f"Số dư còn lại: {current_account.balance:,.0f} VND")
                except ValueError as e:
                    print(f"Lỗi giao dịch: {e}")

            case "4":
                if current_account is None:
                    print("Hệ thống chưa có thông tin tài khoản.")
                    continue
                if not isinstance(current_account, SavingsAccount):
                    print("Tài khoản hiện tại không hỗ trợ tính lãi (không phải Savings hoặc Hybrid).")
                    continue
                print("--- TÍNH LÃI ĐỊNH KỲ ---")
                print(f"Số dư trước tính lãi: {current_account.balance:,.0f} VND")
                print(f"Lãi suất năm: {current_account.interest_rate*100:.1f}%")
                current_account.apply_interest()
                print(f"Số dư mới sau khi cộng lãi: {current_account.balance:,.0f} VND")

            case "5":
                if current_account is None:
                    print("Hệ thống chưa có thông tin tài khoản.")
                    continue
                other_accounts = [acc for acc in accounts if acc is not current_account]
                if not other_accounts:
                    print("Không có tài khoản khác trong hệ thống để so sánh.")
                    continue

                print("--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
                print(f"Tài khoản hiện tại (A): {current_account}")
                print("Danh sách tài khoản khác (B):")
                for i, acc in enumerate(other_accounts):
                    print(f"{i+1}. {acc}")
                try:
                    choice_idx = int(input("Chọn số thứ tự tài khoản đối ứng: ").strip()) - 1
                    if choice_idx < 0 or choice_idx >= len(other_accounts):
                        print("Lựa chọn không hợp lệ.")
                        continue
                    other_acc = other_accounts[choice_idx]
                except ValueError:
                    print("Lựa chọn không hợp lệ.")
                    continue

                try:
                    if current_account < other_acc:
                        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
                    else:
                        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A LỚN HƠN hoặc BẰNG số dư tài khoản B.")
                except TypeError:
                    print("Không thể so sánh do kiểu dữ liệu không phù hợp.")

                try:
                    total = current_account + other_acc
                    print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total:,.0f} VND.")
                except TypeError:
                    print("Không thể cộng do kiểu dữ liệu không phù hợp.")

            case "6":
                if current_account is None:
                    print("Hệ thống chưa có thông tin tài khoản.")
                    continue
                print("--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
                print("1. Thanh toán qua VNPay")
                print("2. Thanh toán qua Viettel Money")
                gateway_choice = input("Chọn cổng thanh toán (1-2): ").strip()
                match gateway_choice:
                    case "1":
                        gateway = VNPayGateway()
                    case "2":
                        gateway = ViettelMoneyGateway()
                    case _:
                        print("Lựa chọn không hợp lệ.")
                        continue

                try:
                    amount_str = input("Nhập số tiền hóa đơn: ").strip().replace(",", "")
                    amount = float(amount_str)
                except ValueError:
                    print("Số tiền không hợp lệ.")
                    continue

                process_payment(gateway, current_account, amount)

            case "7":
                print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
                break

            case _:
                print("Lựa chọn không hợp lệ. Vui lòng nhập từ 1 đến 7.")

main()
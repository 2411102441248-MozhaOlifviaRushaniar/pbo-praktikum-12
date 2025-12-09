import logging
from abc import ABC, abstractmethod

# --- KONFIGURASI LOGGING ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s - %(name)s: %(message)s'
)
LOGGER = logging.getLogger('Checkout')


# --- MODEL DASAR ---
class Order:
    """Class representasi objek pesanan."""

    def __init__(self, customer_name: str, total_price: float):
        self.customer_name = customer_name
        self.total_price = total_price
        self.status = "pending"


# --- ABSTRAKSI (Kontrak untuk OCP & DIP) ---
class IPaymentProcessor(ABC):
    @abstractmethod
    def process(self, order: Order) -> bool:
        pass


class INotificationService(ABC):
    @abstractmethod
    def send(self, order: Order):
        pass


# --- IMPLEMENTASI KONKRIT (Plug-in) ---
class CreditCardProcessor(IPaymentProcessor):
    def process(self, order: Order) -> bool:
        LOGGER.info(f"Payment: Memproses Kartu Kredit untuk {order.customer_name}")
        return True


class EmailNotifier(INotificationService):
    def send(self, order: Order):
        LOGGER.info(f"Notif: Mengirim email konfirmasi ke {order.customer_name}")


# --- KELAS KOORDINATOR (SRP + DIP) ---
class CheckoutService:
    """
    Kelas high-level yang mengatur proses checkout.
    Memenuhi SRP karena hanya mengkoordinasi pembayaran & notifikasi.
    """

    def __init__(self, payment_processor: IPaymentProcessor, notifier: INotificationService):
        self.payment_processor = payment_processor
        self.notifier = notifier

    def run_checkout(self, order: Order) -> bool:
        LOGGER.info(f"Memulai checkout untuk {order.customer_name} - Total: {order.total_price}")

        if self.payment_processor.process(order):
            order.status = "paid"
            self.notifier.send(order)
            LOGGER.info("Checkout Sukses. Status pesanan: PAID.")
            return True

        LOGGER.error("Pembayaran gagal. Transaksi dibatalkan.")
        return False


# ==========================
# PROGRAM UTAMA (DEMO OCP)
# ==========================
if __name__ == "__main__":
    # Skenario 1 → Credit Card Payment
    print("\n--- Skenario 1: Credit Card ---")
    andi_order = Order("Andi", 500000)
    cc_processor = CreditCardProcessor()
    email_service = EmailNotifier()
    checkout_cc = CheckoutService(payment_processor=cc_processor, notifier=email_service)
    checkout_cc.run_checkout(andi_order)

    # Skenario 2 → Pembuktian OCP - Menambah Metode Pembayaran Baru
    print("\n--- Skenario 2: Pembuktian OCP (QRIS) ---")

    class QrisProcessor(IPaymentProcessor):
        def process(self, order: Order) -> bool:
            LOGGER.info(f"Payment: Memproses QRIS untuk {order.customer_name}")
            return True

    budi_order = Order("Budi", 100000)
    qris_processor = QrisProcessor()

    checkout_qris = CheckoutService(payment_processor=qris_processor, notifier=email_service)
    checkout_qris.run_checkout(budi_order)

"""
Sistem Validasi Registrasi Mahasiswa menggunakan SOLID + Logging.
Refactor dari ValidatorManager (God Class) menjadi Rule-Based Validation System.

Author : (Isi Nama Anda)
Date   : (Tanggal Hari Ini)
"""

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Tuple

# --- CONFIG LOGGING ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s: %(message)s"
)
LOGGER = logging.getLogger("Registration")


# =====================================
# MODEL DATA
# =====================================
@dataclass
class StudentRegistration:
    """Data pendaftaran mahasiswa secara sederhana."""
    student_id: str
    name: str
    current_sks: int
    requested_sks: int
    completed_courses: List[str]
    requested_courses: List[str]
    schedule: List[str]


# =====================================
# ABSTRAKSI VALIDATION RULE (DIP)
# =====================================
class IValidationRule(ABC):
    """
    Interface untuk semua rule validasi.

    Method:
        validate(reg: StudentRegistration) -> (bool, str)
    """

    @abstractmethod
    def validate(self, reg: StudentRegistration) -> Tuple[bool, str]:
        """Melakukan validasi dan mengembalikan status + pesan error."""
        pass


# =====================================
# RULE 1 : LIMIT SKS
# =====================================
class SksLimitRule(IValidationRule):
    """Rule validasi batas maksimum SKS."""

    def __init__(self, max_sks: int = 24):
        self.max_sks = max_sks

    def validate(self, reg: StudentRegistration) -> Tuple[bool, str]:
        total = reg.current_sks + reg.requested_sks

        if total > self.max_sks:
            msg = f"Gagal: Melebihi batas SKS: {total}/{self.max_sks}"
            LOGGER.warning(msg)
            return False, msg

        LOGGER.info("Cek SKS: OK")
        return True, ""


# =====================================
# RULE 2 : VALIDASI PRASYARAT
# =====================================
class PrerequisiteRule(IValidationRule):
    """Rule validasi prasyarat mata kuliah."""

    def __init__(self, prereq_map: dict):
        self.prereq_map = prereq_map

    def validate(self, reg: StudentRegistration) -> Tuple[bool, str]:
        for course in reg.requested_courses:
            required = self.prereq_map.get(course, [])
            for req in required:
                if req not in reg.completed_courses:
                    msg = f"Gagal: {req} diperlukan untuk mengambil {course}"
                    LOGGER.warning(msg)
                    return False, msg

        LOGGER.info("Cek Prasyarat: OK")
        return True, ""


# =====================================
# RULE 3 : RULE JADWAL BENTROK (CHALLENGE)
# =====================================
class JadwalBentrokRule(IValidationRule):
    """Rule validasi bentrokan jadwal kuliah."""

    def __init__(self, existing_schedule: List[str]):
        self.existing_schedule = existing_schedule

    def validate(self, reg: StudentRegistration) -> Tuple[bool, str]:
        course_slot_map = {
            "CS101": "Mon-09",
            "CS102": "Tue-11",
            "CS201": "Mon-09",
            "MA101": "Wed-10",
        }

        occupied = set(self.existing_schedule + reg.schedule)

        for course in reg.requested_courses:
            slot = course_slot_map.get(course)
            if slot and slot in occupied:
                msg = f"Gagal: {course} bentrok di slot {slot}"
                LOGGER.warning(msg)
                return False, msg

            if slot:
                occupied.add(slot)

        LOGGER.info("Cek Jadwal: OK")
        return True, ""


# =====================================
# KOORDINATOR UTAMA (SRP + DIP)
# =====================================
class RegistrationService:
    """
    Koordinator proses validasi pendaftaran mahasiswa.
    
    Args:
        rules (List[IValidationRule]): daftar aturan validasi terpisah (DI)
    """

    def __init__(self, rules: List[IValidationRule]):
        self.rules = rules

    def register(self, reg: StudentRegistration) -> Tuple[bool, str]:
        """Menjalankan semua rule validasi berurutan."""
        LOGGER.info(f"Mulai validasi: {reg.name}")

        for rule in self.rules:
            ok, msg = rule.validate(reg)
            if not ok:
                return False, msg

        LOGGER.info("Registrasi BERHASIL ✔")
        return True, "Registrasi berhasil."


# =====================================
# DEMO PROGRAM
# =====================================
if __name__ == "__main__":
    # Data
    prereq_map = {"CS201": ["CS101"]}

    reg = StudentRegistration(
        student_id="01",
        name="Moja",
        current_sks=18,
        requested_sks=6,
        completed_courses=["CS101"],
        requested_courses=["CS201"],
        schedule=["Tue-11"]
    )

    # DI Rules (Tambahkan & lepas seperti lego)
    rules = [
        SksLimitRule(),
        PrerequisiteRule(prereq_map),
        JadwalBentrokRule(existing_schedule=["Mon-09"])  # Challenge OCP!
    ]

    service = RegistrationService(rules)
    ok, msg = service.register(reg)
    print("Hasil:", ok, "|", msg)

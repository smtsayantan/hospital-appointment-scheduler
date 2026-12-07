"""
Project 6: Hospital Appointment Scheduler
Subject: Python Lab (CS 393)
Description: Menu-driven console application to manage doctor details and
             schedule, modify, cancel, and search patient appointments
             with live IST (India) clock, automatic end-of-day cutoff,
             and time-slot conflict detection.
"""

from datetime import datetime, timedelta, timezone

# Indian Standard Time (UTC+05:30) — works on all OSes with zero extra installs
IST = timezone(timedelta(hours=5, minutes=30))


def get_ist_now():
    """Return the current live date and time in IST (India)."""
    return datetime.now(IST)


# Standard clinic slots (24-hr IST); last element automatically defines cutoff time
CLINIC_SLOTS = [
    "09:00", "10:00", "11:00", "12:00",
    "14:00", "15:00", "16:00", "17:00"
]
LAST_SLOT = CLINIC_SLOTS[-1]  # "17:00"

# Dynamic future dates in IST for pre-loaded sample data (never expires on demo day)
_NOW_IST = get_ist_now()
_TODAY_IST = _NOW_IST.date()
_TOMORROW_STR = (_TODAY_IST + timedelta(days=1)).strftime("%Y-%m-%d")
_DAY_AFTER_STR = (_TODAY_IST + timedelta(days=2)).strftime("%Y-%m-%d")
_NOW_STAMP = _NOW_IST.strftime("%Y-%m-%d %H:%M IST")

# Pre-loaded sample doctors (Dictionary keyed by Doctor ID)
doctors = {
    "D101": {"name": "Dr. Ananya Sen", "specialization": "Cardiology"},
    "D102": {"name": "Dr. Rajesh Verma", "specialization": "Orthopedics"},
    "D103": {"name": "Dr. Priya Nair", "specialization": "Pediatrics"},
    "D104": {"name": "Dr. Arjun Das", "specialization": "Cardiology"},
    "D105": {"name": "Dr. Meera Iyer", "specialization": "Dermatology"},
}

# Pre-loaded sample appointments (List of Dictionaries)
appointments = [
    {
        "id": "A1001",
        "doctor_id": "D101",
        "patient_name": "Rohan Chatterjee",
        "patient_age": 42,
        "patient_contact": "9830123456",
        "date": _TOMORROW_STR,
        "time": "10:00",
        "booked_at": _NOW_STAMP,
    },
    {
        "id": "A1002",
        "doctor_id": "D102",
        "patient_name": "Sneha Mukherjee",
        "patient_age": 29,
        "patient_contact": "9874561230",
        "date": _TOMORROW_STR,
        "time": "11:00",
        "booked_at": _NOW_STAMP,
    },
    {
        "id": "A1003",
        "doctor_id": "D103",
        "patient_name": "Aarav Bose",
        "patient_age": 7,
        "patient_contact": "9123456789",
        "date": _DAY_AFTER_STR,
        "time": "14:00",
        "booked_at": _NOW_STAMP,
    },
]

next_appointment_num = 1004


# ==========================================
# MODULE 1: LIVE IST CLOCK, CUTOFF & VALIDATION
# ==========================================

def normalize_date(date_str):
    """Return zero-padded 'YYYY-MM-DD' string, or None if invalid."""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        return None


def normalize_time(time_str):
    """Return zero-padded 24-hour 'HH:MM' string, or None if invalid."""
    try:
        return datetime.strptime(time_str, "%H:%M").strftime("%H:%M")
    except ValueError:
        return None


def is_past_date(date_str):
    """Return True if the normalized date is strictly earlier than today's IST date."""
    chosen_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    return chosen_date < get_ist_now().date()


def is_past_datetime(date_str, time_str):
    """Return True if the combined IST date & time has already started or passed."""
    chosen_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M").replace(tzinfo=IST)
    return chosen_dt <= get_ist_now()


def parse_age(age_str):
    """Return age as int if it is an ASCII number between 1 and 120, else None."""
    if not age_str.isascii():
        return None
    try:
        age = int(age_str)
    except ValueError:
        return None
    return age if 1 <= age <= 120 else None


def validate_contact(contact):
    """Return True if contact is a 10-digit ASCII numeric string."""
    return contact.isascii() and contact.isdigit() and len(contact) == 10


def is_slot_booked(doctor_id, date_str, time_str, exclude_appt_id=None):
    """Check whether a doctor already has an appointment at the given date and time."""
    for appt in appointments:
        if appt["id"] == exclude_appt_id:
            continue
        if (
            appt["doctor_id"] == doctor_id
            and appt["date"] == date_str
            and appt["time"] == time_str
        ):
            return True
    return False


def get_slot_status(doctor_id, date_str, exclude_appt_id=None):
    """Return lists of available, booked, and passed (IST) slots for a doctor on a date."""
    booked = sorted(
        appt["time"]
        for appt in appointments
        if appt["doctor_id"] == doctor_id
        and appt["date"] == date_str
        and appt["id"] != exclude_appt_id
    )
    available = []
    passed = []
    for slot in CLINIC_SLOTS:
        if slot in booked:
            continue
        elif is_past_datetime(date_str, slot):
            passed.append(slot)
        else:
            available.append(slot)
    return available, booked, passed


def is_today_globally_closed():
    """
    Return True if current IST time has reached/passed the last clinic slot,
    OR if all doctors have zero remaining slots available today.
    """
    today_str = get_ist_now().strftime("%Y-%m-%d")
    if is_past_datetime(today_str, LAST_SLOT):
        return True
    if doctors and all(not get_slot_status(doc_id, today_str)[0] for doc_id in doctors):
        return True
    return False


def get_today_booking_status(doctor_id, exclude_appt_id=None):
    """
    Determine whether today's booking is open for the given doctor.
    Returns (is_open: bool, min_date_str: str, reason: str).
    """
    now = get_ist_now()
    today_str = now.strftime("%Y-%m-%d")
    tomorrow_str = (now.date() + timedelta(days=1)).strftime("%Y-%m-%d")

    if is_past_datetime(today_str, LAST_SLOT):
        return (
            False,
            tomorrow_str,
            f"Today's booking ({today_str}) is CLOSED — last clinic slot ({LAST_SLOT} IST) has passed."
        )

    available, _, _ = get_slot_status(doctor_id, today_str, exclude_appt_id=exclude_appt_id)
    if not available:
        return (
            False,
            tomorrow_str,
            f"Today's booking ({today_str}) is CLOSED for {doctors[doctor_id]['name']} — "
            f"all remaining slots up to {LAST_SLOT} IST are booked or passed."
        )

    return True, today_str, "Open"


def print_doctor_table(doc_dict):
    """Display doctors in a formatted table."""
    if not doc_dict:
        print("\n  [!] No doctors found.")
        return
    line = "-" * 62
    print("\n" + line)
    print(f"{'Doctor ID':<12} | {'Doctor Name':<24} | {'Specialization':<20}")
    print(line)
    for doc_id, info in doc_dict.items():
        print(f"{doc_id:<12} | {info['name']:<24} | {info['specialization']:<20}")
    print(line)


def print_appointment_table(appt_list):
    """Display appointments in a formatted table."""
    if not appt_list:
        print("\n  [!] No appointments found.")
        return
    line = "-" * 100
    print("\n" + line)
    print(
        f"{'Appt ID':<8} | {'Date':<10} | {'Time (IST)':<10} | {'Doctor':<20} | "
        f"{'Patient':<18} | {'Age':<4} | {'Contact':<12}"
    )
    print(line)
    for appt in appt_list:
        doc_name = doctors.get(appt["doctor_id"], {}).get("name", appt["doctor_id"])
        print(
            f"{appt['id']:<8} | {appt['date']:<10} | {appt['time']:<10} | "
            f"{doc_name:<20} | {appt['patient_name']:<18} | "
            f"{str(appt['patient_age']):<4} | {appt['patient_contact']:<12}"
        )
    print(line)


# ==========================================
# MODULE 2: DOCTOR MANAGEMENT
# ==========================================

def add_doctor():
    """Add a new doctor record with validation."""
    print("\n--- ADD NEW DOCTOR ---")
    doc_id = input("Enter Doctor ID (e.g., D106): ").strip().upper()
    if not doc_id:
        print("  [Error] Doctor ID cannot be empty.")
        return
    if doc_id in doctors:
        print(f"  [Error] Doctor ID '{doc_id}' already exists.")
        return

    name = input("Enter Doctor Name: ").strip()
    specialization = input("Enter Specialization: ").strip()

    if not name or not specialization:
        print("  [Error] Name and Specialization cannot be empty.")
        return

    doctors[doc_id] = {"name": name, "specialization": specialization}
    print(f"  [Success] {name} ({specialization}) added with ID {doc_id}.")


def view_doctors():
    """Display all doctors or filter doctors by specialization."""
    print("\n--- DOCTOR DIRECTORY ---")
    print("1. View All Doctors")
    print("2. Filter by Specialization")
    choice = input("Choose an option (1-2): ").strip()

    if choice == "1":
        print_doctor_table(doctors)
    elif choice == "2":
        specializations = sorted({info["specialization"] for info in doctors.values()})
        print("Available Specializations:", ", ".join(specializations))
        spec = input("Enter Specialization to filter: ").strip().lower()
        filtered = {
            doc_id: info
            for doc_id, info in doctors.items()
            if info["specialization"].lower() == spec
        }
        print_doctor_table(filtered)
    else:
        print("  [Error] Invalid option.")


# ==========================================
# MODULE 3: SCHEDULING & CONFLICT ENGINE
# ==========================================

def check_available_times():
    """Display free, booked, and passed slots (IST) for a chosen doctor on a date."""
    now = get_ist_now()
    today_str = now.strftime("%Y-%m-%d")

    print("\n--- CHECK AVAILABLE APPOINTMENT TIMES ---")
    print(f"Current IST Date & Time: {now.strftime('%Y-%m-%d %H:%M IST')}")
    print_doctor_table(doctors)

    doc_id = input("Enter Doctor ID: ").strip().upper()
    if doc_id not in doctors:
        print("  [Error] Doctor ID not found.")
        return

    today_open, min_date_str, status_msg = get_today_booking_status(doc_id)
    if not today_open:
        print(f"\n  [Notice] {status_msg}")
        date_prompt = f"Enter Date from {min_date_str} (YYYY-MM-DD | Press ENTER to select {min_date_str}): "
    else:
        date_prompt = f"Enter Date from today {today_str} (YYYY-MM-DD | Press ENTER to select {today_str}): "

    raw_date = input(date_prompt).strip()
    if not raw_date:
        date_str = min_date_str
    else:
        date_str = normalize_date(raw_date)
        if not date_str:
            print("  [Error] Invalid date format. Use YYYY-MM-DD.")
            return

    if is_past_date(date_str):
        print(f"  [Error] {date_str} is a past date. Enter from {min_date_str} onwards.")
        return

    available, booked, passed = get_slot_status(doc_id, date_str)
    print(f"\nSchedule for {doctors[doc_id]['name']} ({doc_id}) on {date_str} (IST):")
    print("  Available Slots :", ", ".join(available) if available else "None (Booking Closed for this date)")
    print("  Booked Slots    :", ", ".join(booked) if booked else "None")
    if passed:
        print("  Passed Slots    :", ", ".join(passed))


def book_appointment():
    """Collect patient & slot details, enforce live IST & end-of-day rules, check conflicts, and confirm."""
    global next_appointment_num
    now = get_ist_now()
    today_str = now.strftime("%Y-%m-%d")

    print("\n--- BOOK NEW APPOINTMENT ---")
    print(f"Current IST Date & Time: {now.strftime('%Y-%m-%d %H:%M IST')}  |  Last Clinic Slot: {LAST_SLOT} IST")

    patient_name = input("Enter Patient Name: ").strip()
    if not patient_name:
        print("  [Error] Patient name cannot be empty.")
        return

    patient_age = parse_age(input("Enter Patient Age: ").strip())
    if patient_age is None:
        print("  [Error] Please enter a valid age between 1 and 120.")
        return

    patient_contact = input("Enter 10-digit Contact Number: ").strip()
    if not validate_contact(patient_contact):
        print("  [Error] Contact number must be exactly 10 digits.")
        return

    print_doctor_table(doctors)
    doc_id = input("Enter Doctor ID: ").strip().upper()
    if doc_id not in doctors:
        print("  [Error] Invalid Doctor ID.")
        return

    # Check if today's booking is still open for this doctor
    today_open, min_date_str, status_msg = get_today_booking_status(doc_id)
    if not today_open:
        print(f"\n  [Notice] {status_msg}")
        date_prompt = (
            f"Enter Appointment Date from {min_date_str} "
            f"(YYYY-MM-DD | Press ENTER to select {min_date_str}): "
        )
    else:
        date_prompt = (
            f"Enter Appointment Date from today {today_str} "
            f"(YYYY-MM-DD | Press ENTER to select {today_str}): "
        )

    raw_date = input(date_prompt).strip()
    if not raw_date:
        date_str = min_date_str
    else:
        date_str = normalize_date(raw_date)
        if not date_str:
            print("  [Error] Invalid date format. Use YYYY-MM-DD.")
            return

    # Block any previous/older dates in IST
    if is_past_date(date_str):
        print(
            f"  [Error] Cannot book an appointment for a past date ({date_str}). "
            f"Please enter from {min_date_str} onwards."
        )
        return

    # Explicitly block today if today's booking is closed
    if date_str == today_str and not today_open:
        print(f"  [Error] {status_msg}")
        print(f"          Please book from {min_date_str} onwards.")
        return

    # Show live IST slot availability before asking for time
    available, booked, passed = get_slot_status(doc_id, date_str)
    print(f"\nSlots for {doctors[doc_id]['name']} on {date_str} (IST):")
    print("  Available :", ", ".join(available) if available else "None")
    print("  Booked    :", ", ".join(booked) if booked else "None")
    if passed:
        print("  Passed    :", ", ".join(passed))

    if not available:
        print(f"  [Error] No open slots left for {doctors[doc_id]['name']} on {date_str}. Please choose another date.")
        return

    time_str = normalize_time(
        input("Enter Appointment Time from Available Slots (24-hr HH:MM): ").strip()
    )
    if not time_str:
        print("  [Error] Invalid time format. Use HH:MM (e.g., 09:00 or 15:00).")
        return

    # Restrict strictly to official clinic slots (blocks bookings after 17:00)
    if time_str not in CLINIC_SLOTS:
        print(
            f"  [Error] '{time_str}' is outside clinic hours. "
            f"Valid slots are: {', '.join(CLINIC_SLOTS)} (IST)."
        )
        return

    # Block any time slot earlier than or equal to current IST time
    if is_past_datetime(date_str, time_str):
        current_time_str = get_ist_now().strftime("%Y-%m-%d %H:%M IST")
        print(
            f"  [Error] Cannot book {date_str} at {time_str} IST — that slot has already passed "
            f"(Current time: {current_time_str})."
        )
        return

    # Core conflict detection check
    if is_slot_booked(doc_id, date_str, time_str):
        print(
            f"\n  [CONFLICT] {doctors[doc_id]['name']} already has an appointment "
            f"on {date_str} at {time_str} IST. Please choose another slot."
        )
        return

    appt_id = f"A{next_appointment_num}"
    next_appointment_num += 1
    booked_timestamp = get_ist_now().strftime("%Y-%m-%d %H:%M IST")

    new_appt = {
        "id": appt_id,
        "doctor_id": doc_id,
        "patient_name": patient_name,
        "patient_age": patient_age,
        "patient_contact": patient_contact,
        "date": date_str,
        "time": time_str,
        "booked_at": booked_timestamp,
    }
    appointments.append(new_appt)

    print("\n" + "=" * 56)
    print("               APPOINTMENT CONFIRMED")
    print("=" * 56)
    print(f"  Appointment ID : {appt_id}")
    print(f"  Patient        : {patient_name} (Age: {patient_age}, Ph: {patient_contact})")
    print(f"  Doctor         : {doctors[doc_id]['name']} ({doctors[doc_id]['specialization']})")
    print(f"  Slot Scheduled : {date_str} at {time_str} IST")
    print(f"  Booked On      : {booked_timestamp}")
    print("=" * 56)


# ==========================================
# MODULE 4: MODIFY, CANCEL & SEARCH
# ==========================================

def find_appointment_by_id(appt_id):
    """Return the appointment dictionary matching appt_id, or None."""
    for appt in appointments:
        if appt["id"].upper() == appt_id.upper():
            return appt
    return None


def modify_appointment():
    """Modify doctor, date, or time with live IST cutoff and conflict checks."""
    now = get_ist_now()
    today_str = now.strftime("%Y-%m-%d")

    print("\n--- MODIFY APPOINTMENT ---")
    print(f"Current IST Date & Time: {now.strftime('%Y-%m-%d %H:%M IST')}")
    appt_id = input("Enter Appointment ID (e.g., A1001): ").strip().upper()
    appt = find_appointment_by_id(appt_id)

    if not appt:
        print(f"  [Error] Appointment '{appt_id}' not found.")
        return

    print("\nCurrent Details:")
    print_appointment_table([appt])
    print("Press ENTER to keep the existing value.")

    new_doc_id = input(f"New Doctor ID [{appt['doctor_id']}]: ").strip().upper()
    if not new_doc_id:
        new_doc_id = appt["doctor_id"]
    elif new_doc_id not in doctors:
        print("  [Error] Invalid Doctor ID. Modification aborted.")
        return

    today_open, min_date_str, status_msg = get_today_booking_status(new_doc_id, exclude_appt_id=appt["id"])
    if not today_open:
        print(f"  [Notice] {status_msg}")
        date_hint = f"Enter from {min_date_str}"
    else:
        date_hint = f"Enter from today {today_str}"

    raw_date = input(
        f"New Date YYYY-MM-DD ({date_hint}) [Press ENTER to keep {appt['date']}]: "
    ).strip()
    if not raw_date:
        new_date = appt["date"]
    else:
        new_date = normalize_date(raw_date)
        if not new_date:
            print("  [Error] Invalid date format. Modification aborted.")
            return

    if is_past_date(new_date):
        print(f"  [Error] Cannot reschedule to a past date ({new_date}). Enter from {min_date_str} onwards.")
        return

    if new_date == today_str and not today_open:
        print(f"  [Error] {status_msg} Modification aborted.")
        return

    available, booked, passed = get_slot_status(new_doc_id, new_date, exclude_appt_id=appt["id"])
    print(f"\nAvailable slots for {doctors[new_doc_id]['name']} on {new_date} (IST):")
    print("  Available :", ", ".join(available) if available else "None")
    print("  Booked    :", ", ".join(booked) if booked else "None")
    if passed:
        print("  Passed    :", ", ".join(passed))

    if not available:
        print(f"  [Error] No open slots available on {new_date}. Modification aborted.")
        return

    raw_time = input(f"New Time in IST HH:MM [Press ENTER to keep {appt['time']}]: ").strip()
    if not raw_time:
        new_time = appt["time"]
    else:
        new_time = normalize_time(raw_time)
        if not new_time:
            print("  [Error] Invalid time format. Modification aborted.")
            return

    if new_time not in CLINIC_SLOTS:
        print(f"  [Error] '{new_time}' is outside clinic slots ({', '.join(CLINIC_SLOTS)}). Modification aborted.")
        return

    if is_past_datetime(new_date, new_time):
        print(f"  [Error] Cannot reschedule to a past IST slot ({new_date} {new_time}). Modification aborted.")
        return

    # Conflict check excluding the current appointment ID
    if is_slot_booked(new_doc_id, new_date, new_time, exclude_appt_id=appt["id"]):
        print(
            f"  [CONFLICT] {doctors[new_doc_id]['name']} is already booked on "
            f"{new_date} at {new_time} IST. Modification failed."
        )
        return

    appt["doctor_id"] = new_doc_id
    appt["date"] = new_date
    appt["time"] = new_time
    appt["booked_at"] = get_ist_now().strftime("%Y-%m-%d %H:%M IST")
    print(f"  [Success] Appointment {appt['id']} updated successfully.")
    print_appointment_table([appt])


def cancel_appointment():
    """Cancel an existing appointment by ID."""
    print("\n--- CANCEL APPOINTMENT ---")
    appt_id = input("Enter Appointment ID to cancel: ").strip().upper()
    appt = find_appointment_by_id(appt_id)

    if not appt:
        print(f"  [Error] Appointment '{appt_id}' not found.")
        return

    print_appointment_table([appt])
    confirm = input("Confirm cancellation? (y/n): ").strip().lower()
    if confirm == "y":
        appointments.remove(appt)
        print(f"  [Success] Appointment {appt_id} has been cancelled.")
    else:
        print("  [Info] Cancellation aborted.")


def search_appointments():
    """Search appointments by patient name or doctor name."""
    print("\n--- SEARCH APPOINTMENTS ---")
    print("1. Search by Patient Name")
    print("2. Search by Doctor Name")
    choice = input("Choose an option (1-2): ").strip()

    if choice == "1":
        query = input("Enter Patient Name (or part of name): ").strip().lower()
        results = [
            appt for appt in appointments
            if query in appt["patient_name"].lower()
        ]
        print_appointment_table(results)
    elif choice == "2":
        query = input("Enter Doctor Name (or part of name): ").strip().lower()
        results = [
            appt for appt in appointments
            if query in doctors.get(appt["doctor_id"], {}).get("name", "").lower()
        ]
        print_appointment_table(results)
    else:
        print("  [Error] Invalid option.")


def view_appointments_by_date():
    """Display all appointments scheduled for a specific date, sorted by time."""
    today_str = get_ist_now().strftime("%Y-%m-%d")
    print("\n--- DATE-WISE APPOINTMENT LIST ---")
    raw_date = input(f"Enter Date (YYYY-MM-DD | Press ENTER to view today {today_str}): ").strip()
    if not raw_date:
        date_str = today_str
    else:
        date_str = normalize_date(raw_date)
        if not date_str:
            print("  [Error] Invalid date format. Use YYYY-MM-DD.")
            return

    results = sorted(
        [appt for appt in appointments if appt["date"] == date_str],
        key=lambda x: x["time"],
    )
    print(f"\nAppointments scheduled for {date_str} (IST):")
    print_appointment_table(results)


def view_all_appointments():
    """Display all scheduled appointments sorted by date and time."""
    print("\n--- ALL SCHEDULED APPOINTMENTS ---")
    sorted_appts = sorted(appointments, key=lambda x: (x["date"], x["time"]))
    print_appointment_table(sorted_appts)


# ==========================================
# MAIN MENU LOOP
# ==========================================

def main():
    while True:
        now = get_ist_now()
        now_display = now.strftime("%Y-%m-%d  |  %H:%M:%S IST")
        tomorrow_str = (now.date() + timedelta(days=1)).strftime("%Y-%m-%d")

        if is_today_globally_closed():
            booking_banner = f"Today's Booking : CLOSED (Book from {tomorrow_str})"
        else:
            booking_banner = f"Today's Booking : OPEN (Last slot: {LAST_SLOT} IST)"

        print("\n" + "=" * 58)
        print("         HOSPITAL APPOINTMENT SCHEDULER (CS 393)")
        print(f"         Live Clock      : {now_display}")
        print(f"         {booking_banner}")
        print("=" * 58)
        print("  1. Add New Doctor")
        print("  2. View / Filter Doctors by Specialization")
        print("  3. Check Available Appointment Times")
        print("  4. Book New Appointment")
        print("  5. Modify Existing Appointment")
        print("  6. Cancel Appointment")
        print("  7. Search Appointments (Patient / Doctor)")
        print("  8. View Date-wise Appointment Schedule")
        print("  9. View All Appointments")
        print("  0. Exit")
        print("=" * 58)

        choice = input("Enter your choice (0-9): ").strip()

        if choice == "1":
            add_doctor()
        elif choice == "2":
            view_doctors()
        elif choice == "3":
            check_available_times()
        elif choice == "4":
            book_appointment()
        elif choice == "5":
            modify_appointment()
        elif choice == "6":
            cancel_appointment()
        elif choice == "7":
            search_appointments()
        elif choice == "8":
            view_appointments_by_date()
        elif choice == "9":
            view_all_appointments()
        elif choice == "0":
            print("\nThank you for using Hospital Appointment Scheduler. Goodbye!")
            break
        else:
            print("  [Error] Invalid menu choice. Please select between 0 and 9.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\nProgram interrupted. Goodbye!")

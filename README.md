# Hospital Appointment Scheduler — Team SPRint (CS 393)
 
A menu-driven Python console application for managing hospital doctors and scheduling patient appointments with a live IST (India) clock, automatic end-of-day cutoff, and real-time double-booking conflict detection.

## Team Details
- **Team Name:** SPRint (Team No. 20)
- **Section:** CSE(3)-Y
- **Project No.:** 6
- **Members:**
  - Sayantan Mallick Thakur (Roll No: 352)
  - Partha Chatterjee (Roll No: 359)
  - Rohan Deb (Roll No: 365)

**Institution:** Dr. B. C. Roy Engineering College, Durgapur  
**Department:** Computer Science & Engineering (3rd Semester)  
**Subject:** Python Lab (CS 393)

## Key Features
- **Doctor Directory:** Add new doctors with unique IDs and filter doctors by specialization
- **Live IST Clock (`UTC+05:30`):** Displays real-time Indian Standard Time with zero external dependencies
- **Smart Cutoff & Past-Slot Blocking:** Blocks previous dates, passed time slots, and automatically closes today's bookings after the last clinic slot (`17:00 IST`) or when all remaining slots are booked
- **Conflict Detection Engine:** Prevents double-booking any doctor for the same date and time slot
- **Full Appointment Management:** Book, reschedule (with conflict re-verification), cancel with confirmation, search by patient or doctor name, and view chronologically sorted date-wise schedules
- **Defensive Input Validation:** Normalizes dates (`YYYY-MM-DD`) and 24-hour times (`HH:MM`), validates age (1–120) and 10-digit contact numbers, and exits cleanly on keyboard interrupts

## Tech Stack
- **Language:** Python 3.x
- **Standard Library:** `datetime` (`datetime`, `timedelta`, `timezone`)
- **Data Structures:** Dictionaries (`doctors`) and Lists of Dictionaries (`appointments`)

## How to Run
1. Clone or download the repository:
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/hospital-appointment-scheduler.git
   cd hospital-appointment-scheduler

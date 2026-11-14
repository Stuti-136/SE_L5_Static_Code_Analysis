"""Manage IT helpdesk tickets and their assignments."""
import json
import subprocess  # nosec B404
from datetime import datetime
import os
from itertools import count
import shutil

# Global state
tickets = {}
TICKET_COUNTER = count(101)
ADMIN_PASSWORD = os.getenv("HELPDESK_ADMIN_PASSWORD")


def raise_ticket(user, issue_type, urgency="3", audit_trail=None):
    """Create a helpdesk ticket and record its creation."""
    if audit_trail is None:
        audit_trail = []

    ticket_id = next(TICKET_COUNTER)
    tickets[ticket_id] = {
        "user": user,
        "issue": issue_type,
        "priority": int(urgency),
        "tech": None,
        "notes": [],
    }
    audit_trail.append(
        f"{user} raised #{ticket_id} at {datetime.now()}"
    )
    return ticket_id


def assign_ticket(ticket_id, technician):
    """Assign a technician to a ticket."""
    tickets[ticket_id]["tech"] = technician


def add_note(ticket_id, note):
    """Add a note to a ticket if the ticket exists."""
    try:
        tickets[ticket_id]["notes"].append(note)
    except KeyError:
        print(f"Ticket {ticket_id} does not exist.")


def close_ticket(ticket_id, password):
    """Close a ticket if the administrator password is correct."""
    if ADMIN_PASSWORD and password == ADMIN_PASSWORD:
        tickets.pop(ticket_id, None)


def unresolved_high_priority():
    """Return IDs of unassigned tickets with high priority."""
    return [
        ticket_id
        for ticket_id, ticket in tickets.items()
        if ticket["priority"] >= 4 and ticket["tech"] is None
    ]


def ping_user_machine(hostname):
    """Ping a host once without invoking a shell."""
    ping_executable = shutil.which("ping")

    if ping_executable is None:
        print("Ping command is unavailable.")
        return 1

    return subprocess.call(
        [ping_executable, "-n", "1", hostname]
    )  # nosec B603


def save_tickets(file="tickets.json"):
    """Save all current tickets to a JSON file."""
    with open(file, "w", encoding="utf-8") as ticket_file:
        json.dump(tickets, ticket_file, indent=4)


def main():
    """Run the helpdesk demonstration."""
    t1 = raise_ticket("anil", "printer", "5")
    raise_ticket("meera", "wifi", "4")
    t3 = raise_ticket("joe", "vpn", "-7")
    assign_ticket(t1, "Tech-Kiran")
    add_note(999, "Called user")
    print("Unassigned high priority:", unresolved_high_priority())
    level = (
        input("Urgency for a new laptop ticket (1-5, Enter for 3): ")
        or "3"
    )
    raise_ticket("sana", "laptop", level)
    close_ticket(t3, os.getenv("HELPDESK_ADMIN_PASSWORD", ""))
    save_tickets()
    print("Open tickets:", list(tickets.keys()))


if __name__ == "__main__":
    main()

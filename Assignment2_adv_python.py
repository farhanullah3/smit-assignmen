"""
Personal Expense Tracker
Topics covered: File I/O, JSON, try/except, requests (bonus)
"""

import json
import csv
import requests
from datetime import date

# ── Config ──────────────────────────────────────────────────────────────────
DATA_FILE  = "expenses.json"
CSV_FILE   = "report.csv"
FOREX_URL  = "https://open.er-api.com/v6/latest/USD"


# ── File helpers ─────────────────────────────────────────────────────────────

def load_expenses() -> list[dict]:
    """Load expenses from JSON file. Returns empty list on first run."""
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []          # first run — file doesn't exist yet
    except json.JSONDecodeError:
        print("⚠  expenses.json is corrupted. Starting with empty list.")
        return []


def save_expenses(expenses: list[dict]) -> None:
    """Persist expenses list to JSON file."""
    with open(DATA_FILE, "w") as f:
        json.dump(expenses, f, indent=2)


# ── Core functions ────────────────────────────────────────────────────────────

def add_expense(amount, category: str, desc: str) -> None:
    """
    Add a new expense entry.
    Raises ValueError if amount is not a positive number.
    """
    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError("Amount must be positive.")
    except (ValueError, TypeError) as e:
        print(f"❌ Invalid amount — {e}")
        return

    expenses = load_expenses()
    expense = {
        "id":          len(expenses) + 1,
        "amount":      amount,
        "category":    category.strip().lower(),
        "description": desc.strip(),
        "date":        str(date.today()),
    }
    expenses.append(expense)
    save_expenses(expenses)
    print(f"✅ Expense #{expense['id']} saved  →  {category} | PKR {amount:.0f} | {desc}")


def view_expenses() -> None:
    """Print all saved expenses in a readable table."""
    expenses = load_expenses()
    if not expenses:
        print("📭 No expenses recorded yet.")
        return

    print(f"\n{'ID':<5} {'Date':<12} {'Category':<14} {'Amount (PKR)':<14} Description")
    print("─" * 65)
    for e in expenses:
        try:
            print(f"{e['id']:<5} {e['date']:<12} {e['category']:<14} {e['amount']:<14.0f} {e['description']}")
        except KeyError as k:
            print(f"⚠  Skipping malformed entry — missing field {k}")
    print()


def total_by_category() -> dict:
    """Return a dict mapping each category to its total spend."""
    expenses = load_expenses()
    totals: dict[str, float] = {}
    for e in expenses:
        try:
            cat    = e["category"]
            amount = e["amount"]
            totals[cat] = totals.get(cat, 0) + amount
        except KeyError as k:
            print(f"⚠  Skipping entry — missing field {k}")
    print("\n📊 Total by Category:")
    for cat, total in totals.items():
        print(f"   {cat:<16} PKR {total:.0f}")
    return totals


def monthly_summary(month: str | None = None) -> float:
    """
    Print total spent in a given month (YYYY-MM).
    Defaults to current month. Also shows USD equivalent via live rate (bonus).
    """
    if month is None:
        month = str(date.today())[:7]   # e.g. "2026-06"

    expenses = load_expenses()
    total = sum(
        e["amount"]
        for e in expenses
        if e.get("date", "").startswith(month)
    )

    print(f"\n📅 Monthly Summary  ({month})")
    print(f"   Total spent : PKR {total:.0f}")

    # ── BONUS: fetch live USD → PKR rate ─────────────────────────────────────
    try:
        resp = requests.get(FOREX_URL, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        pkr_rate = data["rates"]["PKR"]          # PKR per 1 USD
        usd_equiv = total / pkr_rate
        print(f"   Exchange rate: 1 USD = PKR {pkr_rate:.2f}  (live)")
        print(f"   USD equivalent: ${usd_equiv:.2f}")
    except requests.exceptions.ConnectionError:
        print("   (USD rate unavailable — no internet connection)")
    except requests.exceptions.Timeout:
        print("   (USD rate unavailable — request timed out)")
    except (KeyError, ValueError):
        print("   (USD rate unavailable — unexpected API response)")
    except Exception as ex:
        print(f"   (USD rate unavailable — {ex})")

    return total


def export_csv() -> None:
    """Export all expenses to report.csv."""
    expenses = load_expenses()
    if not expenses:
        print("📭 Nothing to export.")
        return

    fields = ["id", "amount", "category", "description", "date"]
    try:
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for e in expenses:
                writer.writerow({k: e.get(k, "") for k in fields})
        print(f"📄 Exported {len(expenses)} expense(s) to {CSV_FILE}")
    except IOError as io_err:
        print(f"❌ Could not write CSV — {io_err}")


# ── Interactive menu ──────────────────────────────────────────────────────────

def menu() -> None:
    print("\n╔══════════════════════════════╗")
    print("║   Personal Expense Tracker   ║")
    print("╚══════════════════════════════╝")
    print(" 1  Add expense")
    print(" 2  View all expenses")
    print(" 3  Total by category")
    print(" 4  Monthly summary")
    print(" 5  Export to CSV")
    print(" 0  Exit")


def run() -> None:
    """Main REPL loop."""
    print("Loading expense data …")
    load_expenses()   # warm-up / validate file on startup

    while True:
        menu()
        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            try:
                amount   = input("  Amount (PKR): ")
                category = input("  Category    : ")
                desc     = input("  Description : ")
                add_expense(amount, category, desc)
            except KeyboardInterrupt:
                print()

        elif choice == "2":
            view_expenses()

        elif choice == "3":
            total_by_category()

        elif choice == "4":
            m = input("  Month [YYYY-MM, blank = current]: ").strip()
            monthly_summary(m if m else None)

        elif choice == "5":
            export_csv()

        elif choice == "0":
            print("👋 Goodbye!")
            break

        else:
            print("❓ Invalid choice — enter 0–5.")


# ── Demo / quick test (runs when executed directly) ───────────────────────────

if __name__ == "__main__":
    import sys

    if "--demo" in sys.argv:
        print("=== DEMO MODE ===\n")
        # Reset for clean demo
        import os
        for f in (DATA_FILE, CSV_FILE):
            if os.path.exists(f): os.remove(f)

        add_expense(500,   "food",      "Lunch at canteen")
        add_expense(200,   "transport", "Bus fare")
        add_expense(1500,  "food",      "Dinner with friends")
        add_expense(300,   "health",    "Pharmacy")
        add_expense(-50,   "food",      "Invalid — negative")    # triggers ValueError
        add_expense("abc", "food",      "Invalid — not a number") # triggers ValueError

        print()
        view_expenses()
        total_by_category()
        monthly_summary()
        export_csv()
    else:
        run()
"""Parvez's workshop planner.

Three commands:
    python workshop.py today                   pieces to finish today for each open order
    python workshop.py late                    orders that will miss their date, and why
    python workshop.py promise bolts 3000      a safe date for a new order

Add --date DD/MM/YYYY to any command to pretend "today" is another day.
Add --bolt-workers N to change how many people make bolts (it was 1 in November).

Only the Python standard library is used.
"""

import argparse
import csv
import math
import re
import sys
from datetime import date, timedelta

# --------------------------------------------------------------------------
# SETTINGS - change these numbers freely
# --------------------------------------------------------------------------

TOTAL_WORKERS = 7            # everyone on the floor
BOLT_WORKERS = 2             # people who make bolts (1 in November)
MACHINES_PER_TYPE = 3        # at most 3 people can work on one part at once
HOURS_PER_DAY = 9
BREAK_HOURS = 1.5
CLOSED_DAY = 6               # 0 = Monday ... 6 = Sunday

# Parvez's estimates, minutes for one worker to make one piece
MINUTES_PER_PIECE = {
    "washers": 1.0,
    "nuts": 2.25,
    "pipes": 3.0,
    "bolts": 3.25,
}

# One-time machine setup per order, in minutes (Parvez's estimates)
SETUP_MINUTES = {
    "washers": 20,
    "nuts": 35,
    "pipes": 20,
    "bolts": 45,
}

# How many bolt machines one bolt worker runs at the same time.
# Parvez confirmed on 22 December 2026 that one bolt worker runs all 3.
MACHINES_PER_BOLT_WORKER = 3
# True lets bolt workers with nothing to do make washers, nuts or pipes
BOLT_WORKERS_CAN_HELP = False

ORDERS_FILE = "data.csv"
LEAVE_FILE = "leave.csv"
COUNTS_DATE = date(2026, 12, 22)   # day the piece counts in data.csv were taken
DEFAULT_YEAR = 2026                # used when a date has no year, like "21/11"
MAX_DAYS_AHEAD = 365               # stop looking after this many days

# --------------------------------------------------------------------------

WORK_MINUTES = (HOURS_PER_DAY - BREAK_HOURS) * 60   # 450 minutes a day

# How Parvez writes each part -> the name the tool uses
PART_NAMES = {
    "washer": "washers", "washers": "washers",
    "nut": "nuts", "nuts": "nuts",
    "bolt": "bolts", "bolts": "bolts",
    "pipe": "pipes", "pipes": "pipes",
}

DATE_PATTERN = re.compile(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?")
EXACT_DATE = re.compile(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?")


# ---------------------------- reading the files ----------------------------

def parse_date(text):
    """Turn a date cell like '21/11/2026' or '21/11' into a date.

    An empty cell means no date (None). Anything else that isn't exactly
    DD/MM or DD/MM/YYYY, like '25-12-2026' or 'soon', stops with a message.
    """
    text = (text or "").strip()
    if text == "":
        return None
    match = EXACT_DATE.fullmatch(text)
    if not match:
        raise ValueError(f"'{text}' is not a date written like 21/11/2026")
    day, month, year = match.groups()
    try:
        return date(int(year) if year else DEFAULT_YEAR, int(month), int(day))
    except ValueError:
        raise ValueError(f"'{text}' is not a real date")


def last_date_in(text):
    """The last date written in a piece of text, e.g. 'Delivered in 2 lots: 3/12, 5/12' -> 5 Dec."""
    found = DATE_PATTERN.findall(text or "")
    if not found:
        return None
    day, month, year = found[-1]
    try:
        return date(int(year) if year else DEFAULT_YEAR, int(month), int(day))
    except ValueError:
        raise ValueError(f"'{text}' has a date that is not real")


def parse_parts(product):
    """Turn 'Nuts+Bolts' or 'BOLT' into a list of part names, e.g. ['nuts', 'bolts']."""
    parts = []
    for word in product.lower().replace("&", "+").split("+"):
        word = word.strip()
        if word not in PART_NAMES:
            raise ValueError(f"unknown product '{product}'")
        parts.append(PART_NAMES[word])
    return parts


def parse_status(status, remarks):
    """Read the Delivery Status column.

    Returns (delivered, delivered_on, pieces_done):
      'Delivered 12/10/2026' -> (True, 12 Oct, None)
      '11,760 sent'          -> (False, None, 11760)
      'approx 4500'          -> (False, None, 4500)
    """
    text = status.strip().lower()
    if text.startswith(("deliver", "del.", "done")):
        return True, last_date_in(status) or last_date_in(remarks), None
    number = re.search(r"\d[\d,]*", text)
    if number:
        return False, None, int(number.group().replace(",", ""))
    if text == "":
        return False, None, None
    raise ValueError(f"can't read delivery status '{status}'")


ORDER_COLUMNS = ["Sr. No.", "Order Date", "Product", "Order Quantity",
                 "Delivery Date", "Delivery Status", "Remarks"]
LEAVE_COLUMNS = ["worker", "job", "leave_from", "leave_to", "date_parvez_was_told"]


def check_columns(row, columns):
    """Stop with a plain message if a column is missing from this row."""
    for column in columns:
        if row.get(column) is None:
            raise ValueError(f"the '{column}' column is missing")


def read_number(text, what):
    """Turn '10,913' into 10913, or stop with a plain message."""
    cleaned = (text or "").replace(",", "").strip()
    if not cleaned.lstrip("-").isdigit():
        raise ValueError(f"{what} '{text}' is not a whole number")
    return int(cleaned)


def load_orders(path):
    """Read data.csv into a list of orders. Bad rows are skipped with a message."""
    orders = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            try:
                check_columns(row, ORDER_COLUMNS)
                ordered = parse_date(row["Order Date"])
                if ordered is None:
                    raise ValueError("there is no order date")
                quantity = read_number(row["Order Quantity"], "quantity")
                if quantity <= 0:
                    raise ValueError(f"the quantity is {quantity}, it must be more than 0")
                due = parse_date(row["Delivery Date"])
                if due and due < ordered:
                    raise ValueError("the delivery date is before the order date")
                delivered, delivered_on, done = parse_status(
                    row["Delivery Status"], row["Remarks"])
                if delivered_on and delivered_on < ordered:
                    raise ValueError("it was delivered before it was ordered")
                if done is not None and done > quantity:
                    raise ValueError(f"{done:,} pieces done is more than the {quantity:,} ordered")
                orders.append({
                    "no": row["Sr. No."].strip(),
                    "ordered": ordered,
                    "parts": parse_parts(row["Product"]),
                    "quantity": quantity,
                    "due": due,
                    "delivered": delivered,
                    "delivered_on": delivered_on,
                    "done": done,
                })
            except ValueError as problem:
                number = (row.get("Sr. No.") or "?").strip()
                print(f"Skipping order {number} (line {line_no} of {path}): {problem}.",
                      file=sys.stderr)
    return orders


def load_leave(path):
    """Read leave.csv into a list of leaves. Bad rows are skipped with a message."""
    leaves = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for line_no, row in enumerate(csv.DictReader(f), start=2):
            try:
                check_columns(row, LEAVE_COLUMNS)
                start, end = parse_date(row["leave_from"]), parse_date(row["leave_to"])
                told = parse_date(row["date_parvez_was_told"]) or start
                if start is None or end is None:
                    raise ValueError("the leave dates are missing")
                if end < start:
                    raise ValueError("the leave ends before it starts")
                job = row["job"].strip().lower()
                leaves.append({
                    "worker": row["worker"].strip(),
                    "group": "bolts" if PART_NAMES.get(job) == "bolts" else "general",
                    "start": start, "end": end, "told": told,
                })
            except ValueError as problem:
                print(f"Skipping leave on line {line_no} of {path}: {problem}.", file=sys.stderr)
    return leaves


# ------------------------------ the planner -------------------------------

def is_open(order, today):
    """Was this order taken but not yet delivered on 'today'?"""
    if order["ordered"] > today:
        return False
    if not order["delivered"]:
        return True
    # Delivered with no date written: assume it went on its due date.
    went = order["delivered_on"] or order["due"]
    return went is not None and went > today


def split(quantity, ways):
    """Split a quantity without losing a piece: split(2501, 2) -> [1251, 1250]."""
    base, extra = divmod(quantity, ways)
    return [base + 1 if i < extra else base for i in range(ways)]


def make_jobs(orders, today):
    """Turn open orders into jobs, one job per part.

    'Nuts+Bolts' 2,500 becomes two jobs of 1,250 each (Parvez said half and half).
    If 'today' is on or after COUNTS_DATE, the job starts from the count in data.csv
    (a blank status means 0 done) on COUNTS_DATE or its order date, whichever is later.
    Before COUNTS_DATE, the job starts on its order date and progress is estimated.
    """
    jobs = []
    for order in orders:
        if not is_open(order, today):
            continue
        # From COUNTS_DATE on, the counts are known: a blank status means 0 done.
        known = today >= COUNTS_DATE
        shares = split(order["quantity"], len(order["parts"]))
        dones = split((order["done"] or 0) if known else 0, len(order["parts"]))
        for part, share, done in zip(order["parts"], shares, dones):
            jobs.append({
                "order": order, "part": part, "left": max(share - done, 0),
                "setup_left": SETUP_MINUTES[part] if done == 0 else 0,
                "start": max(COUNTS_DATE, order["ordered"]) if known else order["ordered"],
                "finish": None, "today": 0,
            })
    return jobs


def workers_free(day, leaves, today, bolt_workers, extra_away):
    """How many bolt workers and other workers are in on this day.

    Only leave Parvez had been told about by 'today' counts.
    extra_away = a group name ('bolts' or 'general') that loses one more person (for promise).
    """
    free = {"bolts": bolt_workers, "general": TOTAL_WORKERS - bolt_workers}
    for leave in leaves:
        if leave["told"] <= today and leave["start"] <= day <= leave["end"]:
            free[leave["group"]] -= 1
    if extra_away:
        free[extra_away] -= 1
    return {group: max(n, 0) for group, n in free.items()}


def plan(jobs, leaves, today, bolt_workers, use_leave=True, extra_away=None):
    """Go day by day, give workers to jobs, and record when each job finishes.

    Each working day:
      - jobs with the earliest promised date go first (no date = last)
      - a job gets as many free workers as its machines allow (3 per part)
      - bolts can only be made by bolt workers; everything else by the others
      - setup time is used up first, then pieces are made
    Fills in job['finish'] and job['today'] (pieces planned for 'today').
    """
    for job in jobs:
        job["finish"], job["today"] = None, 0
    if not jobs:
        return
    day = min(job["start"] for job in jobs)
    last_day = today + timedelta(days=MAX_DAYS_AHEAD)
    leave_list = leaves if use_leave else []

    while day <= last_day and any(job["finish"] is None for job in jobs):
        if day.weekday() != CLOSED_DAY:
            free = workers_free(day, leave_list, today, bolt_workers, extra_away)
            on_machine = {part: 0 for part in MINUTES_PER_PIECE}
            waiting = [j for j in jobs if j["finish"] is None and j["start"] <= day]
            waiting.sort(key=lambda j: (j["order"]["due"] or date.max, j["order"]["ordered"]))
            # Bolts first, so we know which bolt workers are left to help.
            for job in waiting:
                if job["part"] == "bolts":
                    free["bolts"] -= work_one_day(job, free["bolts"], on_machine, day, today)
            if BOLT_WORKERS_CAN_HELP:
                free["general"] += free["bolts"]
            for job in waiting:
                if job["part"] != "bolts":
                    free["general"] -= work_one_day(job, free["general"], on_machine, day, today)
        day += timedelta(days=1)


def work_one_day(job, people_free, on_machine, day, today):
    """Work on one job for one day with the people who are free.

    A bolt worker runs up to MACHINES_PER_BOLT_WORKER machines (never more than
    MACHINES_PER_TYPE); everyone else runs one. Every free machine gets used, so
    2 bolt workers at 2 machines each run all 3 machines.
    Returns how many people it used, so the rest can go to the next job.
    """
    part = job["part"]
    machines_each = min(MACHINES_PER_BOLT_WORKER, MACHINES_PER_TYPE) if part == "bolts" else 1
    machines_left = MACHINES_PER_TYPE - on_machine[part]
    machines = min(people_free * machines_each, machines_left)
    if machines <= 0:
        return 0
    minutes = machines * WORK_MINUTES
    used = min(minutes, job["setup_left"])
    job["setup_left"] -= used
    pieces = min(job["left"], int((minutes - used) // MINUTES_PER_PIECE[part]))
    job["left"] -= pieces
    used += pieces * MINUTES_PER_PIECE[part]
    machines_used = max(1, math.ceil(used / WORK_MINUTES))   # leave spare machines free
    on_machine[part] += machines_used
    if day == today:
        job["today"] = pieces
    if job["left"] == 0 and job["setup_left"] == 0:
        job["finish"] = day
    return math.ceil(machines_used / machines_each)


def order_finish(jobs, order):
    """An order is finished when all its parts are finished (None = not within a year)."""
    finishes = [job["finish"] for job in jobs if job["order"] is order]
    return None if None in finishes else max(finishes)


# ------------------------------- commands ---------------------------------

def show(d, missing="not within a year"):
    """Print a date the way Parvez writes it, with the weekday."""
    return d.strftime("%a %d/%m/%Y") if d else missing


def cmd_today(orders, leaves, today, bolt_workers):
    """Pieces of each open order to finish by the end of 'today'."""
    jobs = make_jobs(orders, today)
    plan(jobs, leaves, today, bolt_workers)
    print(f"Targets for {show(today)}")
    if today.weekday() == CLOSED_DAY:
        print("The workshop is closed today.")
        return
    if not jobs:
        print("No open orders.")
    for job in jobs:
        o = job["order"]
        print(f"  Order {o['no']:>2}  {job['part']:<8} make {job['today']:>6,} today"
              f"   (due {show(o['due'], 'no date written')}, done by plan {show(job['finish'])})")


def cmd_late(orders, leaves, today, bolt_workers):
    """Open orders that will miss their promised date, and whether leave is the reason."""
    with_leave = make_jobs(orders, today)
    plan(with_leave, leaves, today, bolt_workers)
    no_leave = make_jobs(orders, today)
    plan(no_leave, leaves, today, bolt_workers, use_leave=False)

    print(f"Late orders as of {show(today)}")
    found = False
    for order in orders:
        if not is_open(order, today):
            continue
        finish = order_finish(with_leave, order)
        if order["due"] is None:
            print(f"  Order {order['no']}: no promised date written, can't check.")
            continue
        if finish is not None and finish <= order["due"]:
            continue
        found = True
        days_late = (finish - order["due"]).days if finish else None
        without = order_finish(no_leave, order)
        reason = ("leave is the cause: without it, done by " + show(without)
                  if without and without <= order["due"] else
                  "too much work even with everyone in")
        late_text = f"{days_late} day(s) late" if days_late is not None else "very late"
        print(f"  Order {order['no']} ({'+'.join(order['parts'])}, {order['quantity']:,}): "
              f"due {show(order['due'])}, done by {show(finish)}, {late_text}.")
        print(f"      Reason: {reason}. Call this customer now.")
    if not found:
        print("  None. All open orders should be on time.")


def cmd_promise(orders, leaves, today, bolt_workers, product, quantity):
    """Safe date for a new order: plan it after the open orders, with one more person away."""
    try:
        parts = parse_parts(product)
    except ValueError as problem:
        print(f"Can't plan this: {problem}. Use washers, nuts, bolts or pipes.")
        return
    jobs = make_jobs(orders, today)
    new_order = {"no": "new", "ordered": today, "parts": parts, "quantity": quantity,
                 "due": None, "delivered": False, "delivered_on": None, "done": None}
    for part, share in zip(parts, split(quantity, len(parts))):
        jobs.append({"order": new_order, "part": part, "left": share,
                     "setup_left": SETUP_MINUTES[part], "start": today,
                     "finish": None, "today": 0})
    group = "bolts" if "bolts" in parts else "general"
    if group == "bolts" and bolt_workers <= 1:
        print("Only one person makes bolts, so 'one more away' leaves nobody.")
        print("Planning with all bolt workers in instead. Add spare days yourself.")
        group = None
    plan(jobs, leaves, today, bolt_workers, extra_away=group)
    finish = order_finish(jobs, new_order)
    print(f"New order: {quantity:,} {'+'.join(parts)}, taken {show(today)}")
    print(f"  Safe date to promise: {show(finish)}")
    if group:
        print(f"  (planned after the open orders, with one more "
              f"{'bolt worker' if group == 'bolts' else 'worker'} away every day)")


def main():
    """Read the command line, load the files and run one command."""
    parser = argparse.ArgumentParser(description="Delivery planner for Parvez's workshop")
    parser.add_argument("command", choices=["today", "late", "promise"])
    parser.add_argument("product", nargs="?", help="for promise: washers, nuts, bolts or pipes")
    parser.add_argument("quantity", nargs="?", help="for promise: number of pieces")
    parser.add_argument("--date", help="pretend today is this day, DD/MM/YYYY")
    parser.add_argument("--bolt-workers", type=int, default=BOLT_WORKERS)
    parser.add_argument("--orders", default=ORDERS_FILE)
    parser.add_argument("--leave", default=LEAVE_FILE)
    args = parser.parse_args()

    try:
        today = parse_date(args.date) if args.date else date.today()
    except ValueError:
        today = None
    if today is None:
        sys.exit(f"Can't read the date '{args.date}'. Write it like 18/11/2026.")
    try:
        orders = load_orders(args.orders)
        leaves = load_leave(args.leave)
    except FileNotFoundError as problem:
        sys.exit(f"File not found: {problem.filename}")

    if args.command == "today":
        cmd_today(orders, leaves, today, args.bolt_workers)
    elif args.command == "late":
        cmd_late(orders, leaves, today, args.bolt_workers)
    else:
        try:
            quantity = int((args.quantity or "").replace(",", ""))
        except ValueError:
            sys.exit("Usage: python workshop.py promise bolts 3000")
        if not args.product or quantity <= 0:
            sys.exit("Usage: python workshop.py promise bolts 3000")
        cmd_promise(orders, leaves, today, args.bolt_workers, args.product, quantity)


if __name__ == "__main__":
    main()

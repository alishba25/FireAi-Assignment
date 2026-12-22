# Workshop planner for Parvez

Parvez is my uncle. He owns a small workshop that makes pipes, nuts, bolts and washers, within walking distance of my home. He has 7 workers and 3 machines of each type. He gives customers delivery dates by estimate and keeps his orders in a notebook. I visited the workshop on 22 December 2026.

This tool reads his orders from `data.csv` and worker leave from `leave.csv`, and answers three questions:

1. **today**: how many pieces of each open order to finish today
2. **late**: which orders will miss their promised date, and whether leave is the cause
3. **promise**: a safe date to give a customer for a new order, with one more worker away

It uses only the Python standard library. It does not change `data.csv`.

Screen recording (3 minutes): [Demo]](https://drive.google.com/file/d/1_kO63-SqTvdAL4viSiMiw-e4HqqrCP4N/view?usp=sharing)

## The data

- `data.csv`: 21 orders, from 1 October to 17 December 2026. Parvez typed them into a sheet from his order book, and I got the sheet on 22 December.
- `leave.csv`: one leave. The bolt worker who went to his village called on the morning of 18 November to say he'd be away until 27 November.
- Minutes per piece and setup times are Parvez's estimates.

What I changed in data.csv: I removed a junk heading row and a calculated "Worker-days needed" column. I left the spellings, date styles and blanks as he typed them. The tool cleans them in code.

What I checked myself: I visited the workshop on 22 December 2026 and counted the workers (7). I watched how they work and saw them asking each other, and Parvez, how many pieces were done and how many were left. When the tool's dates for his old bolt orders came out far too late, I asked Parvez, and he said one bolt worker runs all 3 bolt machines. I have not compared the sheet with his order book or timed any pieces, so the orders are as he typed them and the times are his estimates.

## How to run it

You need Python 3.9 or newer. Put `workshop.py`, `data.csv` and `leave.csv` in the same folder, then:

```
python workshop.py today
python workshop.py late
python workshop.py promise bolts 3000
```

Options for any command:

- `--date 18/11/2026` pretends today is another day
- `--bolt-workers 1` changes how many people make bolts (the default is 2, which is how many there are now; in November there was 1)
- `--orders file.csv` and `--leave file.csv` read other files

All the workshop numbers are settings at the top of `workshop.py`: workers, machines, hours, breaks, minutes per piece, setup times, `MACHINES_PER_BOLT_WORKER` and `BOLT_WORKERS_CAN_HELP`.

## How it works

- Each working day has 7.5 hours (9 hours minus 1.5 hours of breaks). Sundays are closed.
- Bolts are made only by bolt workers. Washers, nuts and pipes are made by the other workers (7 minus the bolt workers). If `BOLT_WORKERS_CAN_HELP = True`, bolt workers with no bolt work left that day help with other parts.
- There are 3 machines of each type. For washers, nuts and pipes, each worker runs one machine, so at most 3 people work on one part at a time.
- One bolt worker runs all 3 bolt machines by himself (`MACHINES_PER_BOLT_WORKER = 3`, which Parvez confirmed on 22 December 2026). A bolt worker never runs more than 3 machines, and spare machines are still used: with the setting at 2 and 2 bolt workers, all 3 machines run.
- Each order first needs a one-time setup: washers 20 minutes, pipes 20, nuts 35, bolts 45. After that, minutes per piece are washer 1, nut 2¼, pipe 3, bolt 3¼.
- Orders with the earliest promised date are worked on first.
- "Nuts+Bolts" orders are split half and half, as Parvez said for order 14. An odd quantity gives the extra piece to the first part, so none is lost (2,501 becomes 1,251 + 1,250).
- A leave only counts from the day Parvez was told about it.
- For running orders, it starts from the piece counts in the Delivery Status column, taken on `COUNTS_DATE` (22 Dec). An open order with a blank status counts as 0 pieces done, and is planned from `COUNTS_DATE` or its order date, whichever is later. For dates before `COUNTS_DATE` it has no counts, so it estimates progress from each order's start date.

### Updating the piece counts

Parvez must update the piece counts and `COUNTS_DATE` together. The counts in data.csv say how many pieces were done on that date, and the tool plans from that date onwards.

- If he writes new counts but leaves the old `COUNTS_DATE`, the tool adds the work from the old date again on top of the new counts. Orders will look further ahead than they are.
- If he changes `COUNTS_DATE` but keeps the old counts, the tool forgets the work done in between. Orders will look further behind than they are.

### Cleaning done in code

| In data.csv | What the tool does |
|---|---|
| `pipe`, `Pipes`, `BOLT`, `washer` | Same part names |
| `"10,913"` | 10913 |
| `21/11` with no year | Uses 2026 (`DEFAULT_YEAR`) |
| `Delivered 12/10/2026`, `del. 21/10`, `DONE 26/10`, `Done` | Delivered |
| `11,760 sent`, `approx 4500`, `1370` | Not delivered, that many pieces done |
| `Delivered in 2 lots: 3/12, 5/12` | Delivered on the last date (5 Dec) |
| Order 7 has no promised date | Planned last, shown as "no date written", reported as "can't check" |

### Bad rows

A bad row is skipped with a message in plain words, and the rest of the file still runs. A date cell must be exactly DD/MM or DD/MM/YYYY. An empty date cell means "no date". Dates written inside Delivery Status and Remarks are still read as before.

I tested one bad row of each kind, using `bad_data.csv` and `bad_leave.csv`:

```
$ python workshop.py late --date 22/12/2026 --orders bad_data.csv --leave bad_leave.csv
Skipping order 1 (line 2 of bad_data.csv): the quantity is 0, it must be more than 0.
Skipping order 2 (line 3 of bad_data.csv): the quantity is -50, it must be more than 0.
Skipping order 3 (line 4 of bad_data.csv): 1,200 pieces done is more than the 1,000 ordered.
Skipping order 4 (line 5 of bad_data.csv): the delivery date is before the order date.
Skipping order 5 (line 6 of bad_data.csv): the 'Order Quantity' column is missing.
Skipping order 6 (line 7 of bad_data.csv): unknown product 'Screws'.
Skipping order 7 (line 8 of bad_data.csv): there is no order date.
Skipping order 8 (line 9 of bad_data.csv): quantity 'lots' is not a whole number.
Skipping order 9 (line 10 of bad_data.csv): '25-12-2026' is not a date written like 21/11/2026.
Skipping order 10 (line 11 of bad_data.csv): 'soon' is not a date written like 21/11/2026.
Skipping order 11 (line 12 of bad_data.csv): '125/12/2026' is not a date written like 21/11/2026.
Skipping order 12 (line 13 of bad_data.csv): '31/02/2026' is not a real date.
Skipping leave on line 2 of bad_leave.csv: the 'leave_to' column is missing.
Late orders as of Tue 22/12/2026
  None. All open orders should be on time.
```

A wrong `--date` gives: `Can't read the date '32/13/2026'. Write it like 18/11/2026.`

## Real output (run on 22 Dec 2026)

```
$ python workshop.py today --date 22/12/2026
Targets for Tue 22/12/2026
  Order 19  washers  make    230 today   (due Mon 21/12/2026, done by plan Tue 22/12/2026)
  Order 20  nuts     make    600 today   (due Thu 24/12/2026, done by plan Thu 24/12/2026)
  Order 21  pipes    make    150 today   (due Fri 25/12/2026, done by plan Tue 29/12/2026)
```

```
$ python workshop.py late --date 22/12/2026
Late orders as of Tue 22/12/2026
  Order 19 (washers, 11,990): due Mon 21/12/2026, done by Tue 22/12/2026, 1 day(s) late.
      Reason: too much work even with everyone in. Call this customer now.
  Order 21 (pipes, 3,900): due Fri 25/12/2026, done by Tue 29/12/2026, 4 day(s) late.
      Reason: too much work even with everyone in. Call this customer now.
```

```
$ python workshop.py promise bolts 3000 --date 22/12/2026
New order: 3,000 bolts, taken Tue 22/12/2026
  Safe date to promise: Wed 30/12/2026
  (planned after the open orders, with one more bolt worker away every day)
```

## Test: order 14 as of 18 November

Order 14 was 2,500 nuts and bolts, taken on 17 Nov and due 28 Nov. The only bolt worker called on the morning of 18 Nov to say he'd be away until 27 Nov. It was delivered on 3 Dec, 5 days late.

**This test needs `--bolt-workers 1`.** The default is 2 because there are 2 bolt workers now, but in November there was only 1.

```
$ python workshop.py late --date 18/11/2026 --bolt-workers 1
Late orders as of Wed 18/11/2026
  Order 13 (washers, 8,350): due Sat 21/11/2026, done by Mon 23/11/2026, 2 day(s) late.
      Reason: too much work even with everyone in. Call this customer now.
  Order 14 (nuts+bolts, 2,500): due Sat 28/11/2026, done by Tue 01/12/2026, 3 day(s) late.
      Reason: leave is the cause: without it, done by Mon 23/11/2026. Call this customer now.
```

Without `--bolt-workers 1`, the tool thinks a second bolt worker covered the leave, so it misses order 14:

```
$ python workshop.py late --date 18/11/2026
Late orders as of Wed 18/11/2026
  Order 13 (washers, 8,350): due Sat 21/11/2026, done by Tue 24/11/2026, 3 day(s) late.
      Reason: too much work even with everyone in. Call this customer now.
```

Run one day earlier, before Parvez knew about the leave, order 14 is not on the late list:

```
$ python workshop.py late --date 17/11/2026 --bolt-workers 1
Late orders as of Tue 17/11/2026
  Order 13 (washers, 8,350): due Sat 21/11/2026, done by Mon 23/11/2026, 2 day(s) late.
      Reason: too much work even with everyone in. Call this customer now.
```

**What this shows:**

- On the morning Parvez heard about the leave, the tool flagged order 14 and named leave as the cause. That's **10 days before the due date**, so he could have called the customer then.
- It said 1 Dec, 3 days late. The real delivery was 3 Dec, 5 days late, even though Parvez made the bolts himself. So for this order the tool is 2 days too hopeful. The tool doesn't model him at all.
- It also flagged order 13 (washers) as 2 days late. The sheet says only "Done" with no date, so I can't tell if that was right.

## What it gets wrong

1. **Bolt planning needed Parvez's answer.** I first assumed each bolt worker runs one machine. Run on past orders, every bolt order came out 5 to 16 days late, but all were delivered on time, so the assumption didn't fit. I asked Parvez, and he said one bolt worker runs all 3 bolt machines. With that setting, I ran the tool again on the day each past order came in (1 bolt worker before December, 2 after):

   | Order | Due | Delivered | Tool said (1 machine each) | Tool said (3 machines each) |
   |---|---|---|---|---|
   | 3 bolts | 17 Oct | 16 Oct | 29 Oct | 13 Oct |
   | 6 bolts | 26 Oct | 26 Oct | 7 Nov | 24 Oct |
   | 11 bolts | 16 Nov | 14 Nov | 2 Dec | 13 Nov |
   | 18 bolts | 17 Dec | 17 Dec | 22 Dec | 17 Dec |

   Bolts are now within 0 to 3 days, usually a little early. Washers, nuts and pipes didn't change: the tool is within 0 to 4 days of the real delivery, usually early, because it doesn't know about power cuts, machine problems, late material or a man short, which his remarks mention (orders 5, 8, 10, 15). The bolt fix still rests on 4 past orders, so it should be checked against new ones.
2. **Parvez stepping in isn't modelled.** For order 14 the tool was still 2 days too hopeful, so leave can cost more than the tool shows.
3. **The only days off it knows about are Sundays.** It has no list of holidays or other closed days.
4. **Workers are interchangeable** except for bolts. It assumes anyone who isn't a bolt worker can run washer, nut or pipe machines. I haven't checked this with Parvez.
5. **Past progress is guessed.** For dates before 22 Dec it has no piece counts. It assumes work started the day each order came in, and ignores orders that were already finished.
6. **The bolt worker count is one number for every date.** For a date in November, you have to pass `--bolt-workers 1` yourself.
7. **Promise puts the new order last**, after every open order. Parvez may want to push an urgent customer ahead.
8. **Order 10 and 11's dates are out of order** in the sheet. The tool sorts by promised date, so this doesn't break anything, but the typing mistake is still in the data.

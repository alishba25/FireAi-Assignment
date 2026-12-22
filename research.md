# Research

Person: Parvez, my uncle and the owner of the workshop. I can walk there from home.

## The problem

His workshop makes pipes, nuts, bolts and other parts, with 7 workers and about 3 orders open at a time.
He tells customers a delivery date by estimate. His order book has part, promised date and quantity but no proper records of what is done or is being done and a worker keeps the count of finished pieces in his head.
An order of about 2,500 nuts and bolts went 5 days late because a worker left for his village.
Late orders cost him money and customers, and he ends up doing the missing worker's job himself.
He needs three answers: a date he can still meet if one worker is away, how many pieces of each order to finish today, and which customers to call early when someone is on leave.

My tool: a small Python script he runs (or I run and send him on WhatsApp). One command gives a promise date for a new order, assuming one more worker than planned is away, as a safety margin. One gives today's target pieces per order. One lists the orders that go late because of leave.

Data: 21 orders copied from his book on 22 Dec, leave dates for 1 worker from Parvez, and Parvez's estimates for one worker on one machine: a setup once per order (about 20 minutes for washers and pipes, 35 for nuts, 45 for bolts), then about 1 minute a washer, 2¼ minutes a nut, 3 minutes a pipe and 3¼ minutes a bolt. The workshop runs 9 hours a day and is closed on Sundays. The leave dates are for the worker who went to his village.
These times are his estimates, not measurements. A real day's count could check them later.
How I'll know it works: run it on the old orders and check whether it would have warned him about the 2,500-piece order, and how many days earlier.

## What already exists

I asked Parvez about apps. The ones he has come across are for big businesses, and he said most of his workers would not understand them. He uses a notebook and nothing else.

Vyapar (https://vyaparapp.in) is a billing, GST and stock app that many small Indian shops use on their phones. You can give an order a due date and see which deliveries are pending. It does not track who is on leave or work out a date for you. Most of the app is invoices and payments, which is not his problem.

Prodio (https://www.capterra.co.uk/software/161307/prodio) is production planning for small workshops: orders, tasks for each worker, capacity and time tracking. It is much closer to what he needs, but its cheapest plan is listed at $97 a month billed yearly, for up to 10 workers, every machine and worker has to be set up first, and the schedule only works if workers log their own work on the floor. Parvez told me his workers would not use an app.

So one tool is too simple and the other asks too much of his workers. Mine only needs Parvez to update a few numbers, and works out the dates itself.

## What I read

1. Responding to customer enquiries in Make-to-Order companies: problems and solutions, Kingsman, Hendry, Mercer and de Souza
   https://scielo.br/j/prod/a/ymxDG9nq7bbKRBwfQBzQp4N/?lang=en

   - Firms that make to order often quote a delivery date without checking how much work is already booked, so orders arrive late or at a loss.
   - Useful for Parvez: before giving a date, check it against the orders already waiting. That is what my date feature does.
   - Does not fit: its bidding and win-probability models are for firms competing on price, and it is from 1996 with no results, so I use it for the idea, not as proof.

2. Drum-Buffer-Rope case study of a small company in Solapur, Nishant Kumar, IIM Calcutta, 2013
   https://studentlive.iimcal.ac.in/sites/all/files/pdfs/wps_731.pdf

   - A Solapur machine shop making parts for engine makers had about 65% on-time delivery, with absent workers and breakdowns upsetting the plan. It planned around its slowest machine, added time buffers and marked orders green, yellow or red, and says it reached 95%.
   - Useful for Parvez: a buffer protects the promise. Assuming one extra worker away is a small buffer, and the green, yellow, red idea could go on his daily list.
   - Does not fit: they used three years of data and 1,000 simulations, and it recommends a dedicated buffer manager. Parvez has a notebook and does that job himself.

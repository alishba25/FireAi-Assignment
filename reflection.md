# Reflection

## What I got wrong at the start

I assumed one bolt worker runs one machine. Nobody told me that. When I ran the tool on Parvez's old orders, all four bolt orders came out 5 to 16 days late, and every one of them had been delivered on time. I asked him why, and he said one man runs all 3 bolt machines. I changed the setting and the dates came within 3 days of the real ones. I should have asked him before any code was written.

I also left Parvez out of the plan. For order 14, the tool says 1 December. The real delivery was 3 December, even with him making the bolts himself. I still don't know where those 2 days went.

## What I would cut

The `BOLT_WORKERS_CAN_HELP` setting. It is off, and I never asked Parvez if his bolt workers do other jobs. It's a guess with a switch on it.

I'd also get rid of `COUNTS_DATE` as something to edit by hand. Parvez has to change it every time he updates the piece counts, and if he forgets, the targets are wrong and nothing warns him. The date should sit in the sheet next to the counts.

## Where AI helped

AI wrote the code for me, and that saved me a lot of time. I didn't take its dates on trust. I ran the tool on Parvez's past orders and compared its dates with the real deliveries. That is how the bolt mistake showed up. The code ran fine with the wrong number in it, and only Parvez could tell me the right one.

## Where AI wasted my time

It did research I didn't need, and that cost me time. What the tool needed most came from Parvez: his order sheet, his time estimates and the answer about the bolt machines.

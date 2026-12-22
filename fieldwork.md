# Fieldwork

## The visit

I went to Parvez's workshop on 22 December 2026. It is walking distance from my home. I got there around 11 am and left just after 11:47, when I took the second photo.

Workers were on different machines when I walked in. The workshop has 3 machines of each type. I counted 7 workers in total. Only 3 are in my photos because the others were resting.

At 11:12 am, two workers, each at his own machine. The long metal bars are on the floor.

![Workshop at 11:12 am](photos/workshop-1112.png)

At 11:47 am, three workers at three machines. The wall clock shows about 11:45.

![Workshop at 11:47 am](photos/workshop-1147.png)

## Talking to Parvez

Parvez is my uncle and he owns the workshop. These are the three main things he told me, in my words:

1. They find it hard to track parts. The count has gone wrong many times because of human error.
2. People fall sick and machines go out often, so he can't work out a proper delivery date with buffer days. Customers have gotten angry with him many times.
3. He would love to know what he has to finish by the end of each day. It would make tracking easier.

What surprised me was how much his workers depend on him to remember things. While I was there, 2 workers came and asked him how many nuts were done and how many more were needed. The same thing happened with one pipe order. He had to answer from memory.

I also asked him about the late order of 2,500 nuts and bolts (order 14). The worker who makes bolts called on the morning of 18 November. He had an emergency and would be on leave till the 27th. He was the only one making bolts then, and there was no time to find a backup, so Parvez finished the order himself. Half of it was nuts and half was bolts. Now he has 2 people who make bolts.

Some smaller things he told me:

- One bolt worker runs all 3 bolt machines by himself.
- The day is 9 hours, and 1.5 of those are breaks.
- Nobody had counted orders 19, 20 and 21 again when I asked, so data.csv has the latest numbers.

## The data

data.csv has 21 orders, from 1 October to 17 December 2026. I asked Parvez to put his orders in a sheet for me. He typed them, I didn't. I got the sheet on 22 December.

I removed a junk heading row and a calculated column called "Worker-days needed". The spellings, date styles and blanks are how he gave them.

Order 7 has no promised date. Order 10 (7 November) is listed before order 11 (4 November). I think he made a mistake while typing, but I haven't checked it against his book.

## What I checked, and what I didn't

I watched how the workers depend on each other. They kept asking each other for counts and what had to be done next. I also went through what could go wrong with a delivery. Parvez doesn't calculate any of that properly before he gives a customer a fixed date.

The first version of my tool gave dates for his old bolt orders that were far too late. I asked him why, and that is how I found out about one worker running all 3 bolt machines.

I have compared the sheet with his order book. I have not timed any pieces so the times in the tool are his estimates.
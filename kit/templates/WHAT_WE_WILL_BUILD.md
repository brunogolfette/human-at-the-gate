# What we will build

<!-- One page. Product writes it after the answer to the first message, in the person's words and language. The person
says "approved" or what should change. Without the "approved", nothing is built. Copy it to hatg/.
In front, the person reads only the 7 parts below: no file names, no event numbers, no forecast in points, no method
words. Everything else goes after the mark "only for the AI / for whoever looks after the method": on the page it stays
folded. -->

**In one sentence:** <what it is, for whom, for what>

## The problem

<in the person's words, with the real case they told>

## For whom

<who uses it, on which device, how often>

## What goes in (the first version)

1. <what the person will be able to do>

**What it will look like:** <in words, one line per situation; never a drawing made of characters>

- When it opens, with nothing filled in: <what the person sees and what the screen says>
- When everything is right: <what appears, in the order in which it appears>
- When something is missing or in doubt: <what the screen says, and why, item by item>

## What stays out

- <what this version does not do, said plainly>

## How we will know it worked

<one measure only: the number, how it is measured and who measures it>

<!-- If the criterion says "all", "every" or "100%", write the closed list below, item by item, in the person's words. If
they did not give the list, do not invent it: ask "what is the list?" in "Questions". -->

**The closed list** (when the criterion says "all", "every" or "100%"): <the items, one by one; or "does not apply">

## Questions for you (3 at most)

- <what could be read in two ways and changes what the person will see; they answer it together with the "approved">

<!-- only for the AI / for whoever looks after the method -->

## The environment (checked at the opening)

<!-- From the last `environment` event. Every "unknown" becomes a spike, the first of the "first pieces", before any epic. -->

- Network: <yes / no / unknown> · <what was tried and what happened>
- Data: <yes / no / unknown> · <what is in hatg/data/ and whether it opens>
- Access: <yes / no / unknown> · <repositories, keys, tools>

## The limits

- Time: <...> · Cost: <...>
- Can never happen: <...>
- Dependencies: <may I install things in a local folder of the project? yes / no>

## Assumptions

- <what I assumed and the person did not say; the ones that change what they see become a question, above>

## The first pieces

<One line each: an epic (a delivery) or a spike (a question), with its cost forecast, said as a forecast, and its base
(python hatg/kit/tools/events.py forecast). The architect cuts and sizes them after the "approved". The "worth it?" of a spike goes
to the person in a call, in their words ("it costs about N% of the limit of your plan: is it worth it?").>

- Spike (if the environment has an "unknown", it comes before any epic): <the question> · forecast: <...> (base: <...>)
- Epic: <what will be ready> · forecast: <...> (base: <...>)

## The sources

<Where each thing came from: the files in hatg/data/, the event numbers. Here, and not in the 7 parts in front.>

---

**The person:** <"approved" or what changes>, on <YYYY-MM-DD, time>, in their words: "<quote>" (event <N>)

# Spike <NNN>: <the question, as a question, in the person's words>

**Initiative:** INI-<NN> · **Origin decision:** event <N> · **Worth it:** event <N> (the person's decision)

**Forecast:** <plan points, with the base> · **Cost ceiling:** <points; when reached, stop and answer with what there is> ·
**Time box:** <hours> · **Cut:** <YYYY-MM-DD, time> · **Written by:** the architect · **Class:** A (a spike does not change
the code of the product; what it delivers is an answer)

## The question (fixed)

<One question. If there are two, they are two spikes. It does not change during the spike. If it cannot be answered as
written (data is missing, it is not allowed, it does not fit the time), stop and record a call: changing the question is
the person's decision, in decisions/.>

## Why it matters

<Which decision waits for this answer.>

## How we will answer

<The data, the method and the measure, written BEFORE looking at the result.>

## What each answer changes

| If the answer is | Then |
|---|---|
| <yes / above the bar> | <consequence> |
| <no / below the bar> | <consequence> |
| <it could not be answered in time> | <consequence> |

## The answer

<At the end: the result, the number with its source, the uncertainty and the decision it feeds.>

## The review

<The reviewer checks it in REVIEW.md, in this folder, and says APPROVED or CHANGES. The person decides whether to accept
the answer. Only then coordination records: python hatg/kit/tools/events.py add --type spike --role coordination --item spike-<NNN>
--result answered --decision <id of the person's decision> --text "<the answer in one line, in the person's words>">

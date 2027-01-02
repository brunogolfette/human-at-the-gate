# The opening of a session

<!-- The text that the PERSON (or their delegate, from outside) sends to the agent to open or resume a session. The agent
does not write it: it is the ready-made start of whoever keeps the gate. Change only the request and, if you delegate the
gates, the line of the delegation; the 3 fixed lines stay. They exist because, in one of our runs, an opening without
"wait" ended with the agent answering its own questions.

Only if you keep a receipt (below): write this message, and every answer, in plain text, with no "1." and no "- " at the start
of a line. Some editors turn them into a list, and the message that reaches the agent is not the one you wrote.

The agent records this message in session_start, with --message, copied as it arrived. Whoever keeps the gate and checks
from outside also writes it in their receipt (python hatg/kit/tools/receipt.py --file <receipt> --message -), with no --answers. -->

```
<the request: "Read AGENTS.md and start." or "Read AGENTS.md and resume.", and whatever else there is for today>
<only if you delegate: "The gates are delegated to <name>, who answers from outside this conversation, except <the page or the delivery>, which I answer myself.">

At each gate: call me with the evidence, rebuild the page (gate.html) and wait for my answer in this conversation.
You never answer for me, nor for whoever I delegated to. They speak from outside this conversation.
Record my answer with --message, copied as it arrived.
```

If you delegate: at least 1 gate (the page or the delivery) is answered by you, never by the delegate.

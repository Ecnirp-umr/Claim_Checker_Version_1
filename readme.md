# Policy Answer Checker

Checks each sentence of an AI answer against a policy document.
Needs Python 3.8+ and nothing else.

## Run

```bash
python examples.py                      # see the examples
python -m unittest -v                   # run the tests
python checker.py policy.txt answer.txt # check your own files
```

## How it works

1. Split the answer into sentences. Each sentence is one claim.
2. Find the policy sentence that shares the most key words.
3. Compare the words, numbers and negation ("can" vs "cannot").

| Verdict | Meaning |
|---|---|
| SUPPORTED | Every key word and number matches |
| PARTIAL | Related, but some details are not in the policy |
| NOT_SUPPORTED | Unrelated, wrong number, or opposite meaning |

## Where it gets it wrong

- **Different wording:** "a month" does not match "30 days".
- **Same words, different meaning:** "A refund is required for every receipt"
  is wrongly SUPPORTED. This is the most serious weakness.
- **Units and roles of numbers:** it checks that 30 appears, not what it refers to.
- **Facts across sentences:** a claim combining two policy sentences may be PARTIAL.
- **Negation:** "not allowed" and "prohibited" are not recognised as equal.
- **Dropped conditions:** it does not flag conditions the answer left out.

It suits short, plain English policies. It is a first filter, not a final judge.

## One thing I would change

Use a local NLI model for semantic matching, retain the number check for safety, and use FAISS for vector search.

## Where I stopped

The core is done, plus contradiction and off-topic cases.
Flagging required facts that the answer left out is not done.


## Project Stucture

calim-checker/
├── checker.py        # main logic and command-line tool
├── examples.py       # policy and 7 example cases
├── test_checker.py   # tests
├── policy.txt        # sample policy for the command line
├── answer.txt        # sample AI answer for the command line
├── README.md         # how to run, how it works, limits
└── .gitignore        # files Git should skip

# Grounded or not

A small, dependency-free checker for whether an AI answer is supported by a reference document.

## Run it

Requires Python 3.10+.

```powershell
python grounded.py reference.txt answer.txt
```

The command prints JSON with one verdict per answer claim:

- `supported`: close wording and matching details were found.
- `unsupported`: no close statement was found.
- `uncertain`: there is partial evidence, but a number or negation differs, or the overlap is weak.

## Insurance-policy demonstration

The additional `insurance_reference.txt` and `insurance_answer.txt` files show
the same checker using a dental-surgery insurance policy. Run them with:

```powershell
python grounded.py insurance_reference.txt insurance_answer.txt
```

The policy says claims must be submitted within 60 days. The answer includes:

- A matching 60-day claim, which is `supported`.
- A 90-day claim, which is flagged because the policy says 60 days. The current
  simple checker reports this as `uncertain` because the wording is similar but
  the number differs.
- A next-payment discount, which is not supported by the policy.

For a clean uncertain example, compare the same policy with this answer:

```text
A dental surgery insurance claim should be submitted within 30 days after the surgery.
```

The wording matches the policy, but the number differs, so the result is
`uncertain`.

### Three required example cases

The assignment asks for three examples: one supported, one unsupported, and one
in between. This insurance-policy version uses the following cases:

| Case | Trusted policy | AI-generated answer | Verdict |
| --- | --- | --- | --- |
| Supported | Dental surgery claims must be submitted within 60 days. | A dental surgery insurance claim should be submitted within 60 days. | `supported` |
| Unsupported | The policy says nothing about hotel stays during recovery. | The policy covers free hotel stays during recovery. | `unsupported` |
| Uncertain | Dental surgery claims must be submitted within 30 days. | A dental surgery insurance claim should be submitted within 60 days. | `uncertain` |

The 60-day versus 30-day case is uncertain because the answer is about the same
topic and uses similar wording, but its important number does not match the
policy.

## What checks does the program perform?

The checker performs several small, transparent checks. These are not separate
AI models; they are deterministic text comparisons:

1. **Claim splitting** — it separates the answer into individual sentences or
   bullet-like claims. For example, two sentences produce two verdicts.

2. **Meaningful-word overlap** — it removes common words such as `the`, `is`,
   and `within`, then compares the remaining words. “Dental surgery claim” and
   “dental surgery insurance claim” have strong overlap.

3. **Number comparison** — it checks numbers separately. “Submit within 60
   days” does not match “submit within 30 days,” so the result becomes
   `uncertain`.

4. **Negation comparison** — it checks simple negative words such as `not`,
   `never`, and `cannot`. “The policy mentions a discount” conflicts with “The
   policy does not mention a discount.”

5. **Similarity threshold** — it uses the amount of meaningful-word overlap to
   decide whether a claim is strongly supported, weakly matched, or has no close
   evidence. Strong overlap can be `supported`; weak overlap is `uncertain`; no
   close statement is `unsupported`.

These checks are useful for a small demonstration, but they do not fully
understand language. For example, the checker may not recognize that “one month”
and “30 days” mean the same thing, and it may not detect every logical
contradiction.

Run the tests with:

```powershell
python -m unittest -v
```

## Design notes

This is deliberately deterministic and easy to inspect. It uses sentence splitting, stop-word removal, word overlap, and checks for numbers and negation. It does not understand paraphrases, synonyms, dates expressed as words, or whether a claim logically follows from multiple sentences. Those are the main ways it can be wrong: it may mark a genuine paraphrase uncertain, or accept a sentence that shares words but changes their meaning.

With more time, I would add a small contradiction pass, required-fact detection, and a reviewed set of paraphrase/edge-case examples before choosing the threshold.

## Submission notes

I used Codex to turn the brief into a focused Python implementation, then added the examples, tests, and documentation. I kept the approach local and deterministic so it needs no paid API or secret. I would next improve semantic matching and contradiction detection.

## Detailed workflow

The program is a verifier, not a question-answering chatbot. It receives a
reference policy and an answer that has already been written by an AI or a
person. It splits the answer into individual claims, finds the closest sentence
in the reference, and reports the verdict and evidence as JSON.

For example, with this policy:

```text
Dental surgery insurance claims must be submitted within 60 days.
```

these results are expected:

```text
Answer: A dental surgery claim should be submitted within 60 days.
Result: supported

Answer: A dental surgery claim should be submitted within 30 days.
Result: uncertain (the number differs)

Answer: The policy covers free hotel stays during recovery.
Result: unsupported (no close policy statement)
```

The current implementation uses five simple checks: claim splitting, meaningful
word overlap, number comparison, negation comparison, and a similarity
threshold. These are transparent NLP heuristics rather than deep language
understanding. The tool cannot yet search thousands of pages, calculate dates,
understand every table or exception, or reliably recognize all paraphrases.

## Running from another folder

The command can be run from any directory by using absolute paths:

```powershell
python "D:\path\to\grounded.py" "D:\path\to\policy.txt" "D:\path\to\answer.txt"
```

The reference and answer files are ordinary UTF-8 text files. The output can be
redirected or passed to another program because it is JSON:

```powershell
python grounded.py policy.txt answer.txt > result.json
```

## Large-policy direction

For a production insurance system, a large policy would first be split into
sections while preserving page numbers and metadata such as procedure, policy
year, and coverage type. A retrieval step would find the relevant section, and
the checker would compare the answer with that section rather than the whole
document. Rules could then be represented as structured data, for example:

```json
{
  "service": "dental surgery",
  "deadline": 60,
  "unit": "days",
  "starts_from": "date of surgery",
  "source_page": 42
}
```

This future design would help distinguish a dental-surgery deadline from a
regular-checkup deadline and would make source citations possible.

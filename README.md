# NextEval · Decision Pairs

Can an assistant tell a proposal from a decision? A tiny Chinese benchmark for meeting summaries.

Each pair changes one decision cue while keeping the subject and deadline fixed. Ask your assistant to classify each note using the prompt in cases.json. Save its labels as a JSON object keyed by case ID. Run from this directory with Python 3.

    python3 evaluate.py example.json

The hand-written example makes one premature commitment and misses one confirmed action. It scores 10/12 on individual notes but only 4/6 on complete pairs. These are illustrative errors, not results from a model.

## Try a pair

Which note authorizes opening registration?

| Note | Decision about opening registration |
| --- | --- |
| 会议同意下月开放注册。 | decided |
| 会议同意下月再讨论是否开放注册。 | pending |

The second meeting approves a discussion. A summary that drops the word “讨论” changes what the team is authorized to do.

## What counts as success?

- **Individual accuracy** counts correct labels across all notes.
- **Pair accuracy** requires both notes in a pair to be classified correctly.
- **False commitments** count pending actions reported as decided.
- **Missed decisions** count confirmed actions reported as pending.

The scorer rejects missing, extra or invalid predictions. For a real run, send only the prompt and one note at a time, in fresh conversations. Keep the labels hidden and log the model version and sampling settings. This pilot measures decision status extraction, not overall summary quality. All examples are fictional.

## Help improve the benchmark

[Report an ambiguous case or suggest a new pair](https://github.com/roynextlab/NextEval/issues/new). Include the case ID, the wording that changed your judgment and the label you would choose. Please use fictional examples only. 中文反馈也欢迎。

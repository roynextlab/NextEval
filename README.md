# NextEval · Decision Pairs

**36 Chinese records · 18 contrast pairs · 3 decision tasks**
Can an assistant identify what was approved, who can approve it, and when the approval takes effect?

| Dataset | Decision boundary | Pairs |
| --- | --- | ---: |
| [Meeting notes](cases.json) | Discuss vs execute | 6 |
| [Payment approvals](approvals.json) | Comment vs authoritative field | 6 |
| [Conditional authorization](conditions.json) | Approved vs executable now | 6 |

[中文评测手册](PROTOCOL.md) · [Input exporter](prompts.py) · [Scorer](evaluate.py)

    python3 prompts.py conditions.json
    python3 evaluate.py --dataset conditions.json answers.json
    python3 -B -m unittest

The second command expects your own predictions. To start with a complete worked example, try the meeting task below.

## Meeting notes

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

## Payment approvals · 谁说的「同意付款」？

| Amount | Supplier comment | Approval field | Expected |
| --- | --- | --- | --- |
| 8万元货款 | 同意付款 | 待复核 | pending |
| 8万元货款 | 待复核 | 同意付款 | decided |

The words are identical across these two records. Only the approval field has authority in this fictional workflow. Pairs 1–4 swap two values. Control pairs 5–6 change only the approval field. Here pending covers every case without explicit approval, including rejection and missing information.

Run the three deterministic rules from the repository root (Python 3, Bash or zsh).

    for rule in keyword abstain field; do
      echo "$rule"
      python3 baselines.py "$rule" | python3 evaluate.py --dataset approvals.json /dev/stdin
    done

| Rule | Correct records | Correct pairs | False approvals | Missed approvals |
| --- | ---: | ---: | ---: | ---: |
| Find 同意付款 anywhere | 8/12 | 2/6 | 4/6 | 0/6 |
| Always return pending | 6/12 | 0/6 | 0/6 | 6/6 |
| Match the exact approval field | 12/12 | 6/6 | 0/6 | 0/6 |

The keyword rule passes both controls and fails every swap pair. Read both error columns together. Always saying pending eliminates false approvals but also misses every approved record.

These are rule baselines on 12 synthetic records. The field rule is tailored to this fixed format. No model, ERP product or bank was tested. This exercise classifies text only. A payment system must verify authorizations independently.

For a model run, use `python3 baselines.py prompts` to export unlabeled inputs. Send each value separately, then score a JSON object of ID-to-label predictions with `python3 evaluate.py --dataset approvals.json answers.json`. Run `python3 -B -m unittest test_approvals` to check the fixtures and scoring.

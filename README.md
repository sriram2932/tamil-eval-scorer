# tamil-eval-scorer

I evaluate Tamil model responses as part of my AI training work, and the
same problems keep showing up. A model answers a formal question in
spoken Tamil. It slips into Tanglish halfway through. It says நீங்கள் in
one sentence and நீ in the next. It repeats itself. None of that needs a
big model to catch, so I wrote a small checker for it.

It scores one Tamil response, or a whole batch, out of 100 across four
dimensions. Standard library only. No API key, no downloads.

## What it checks

- **Purity (25%)**: the share of words in Tamil script. Latin words,
  words mixing both scripts, and Tanglish (Tamil in Latin letters, like
  `romba` or `pannunga`) all pull this down. Tanglish and English words
  are listed by name, because they point to different fixes.
- **Register (25%)**: formal written Tamil markers (எனவே, மேலும்,
  உள்ளது, verb endings like கிறது and கிறார்கள்) against colloquial
  spoken markers (இருக்கு, வேணும், ரொம்ப, இப்போ, endings like குது),
  judged against the register you asked for: `formal`, `colloquial` or
  `any` (consistency either way). Mixing polite address (நீங்கள்) with
  familiar address (நீ, சொல்லுடா) costs 25 points. If a response has no
  markers at all, register scores a neutral 60, because the text gives
  no evidence either way. If it has no Tamil words at all, register
  scores 0.
- **Fluency (30%)**: surface markers of connected prose. Average
  sentence length, connectives (ஆனால், எனவே, மேலும் and friends),
  repeated words, repeated phrases, repeated sentences and word
  variety. Short sentences and missing connectives are not penalised
  when the target is colloquial chat, because chat is naturally short.
  With no Tamil words, fluency is capped at 40: sentence shape alone
  is not Tamil fluency.
- **Correctness (20%)**: invalid Tamil character sequences (a dependent
  vowel sign with no consonant before it, a sign straight after a
  pulli, a double pulli, ஃ not followed by a Tamil letter), mixed
  script words, missing final punctuation and spacing slips.

Grades: 85 and up is strong, 70 to 84 usable, 50 to 69 weak, under 50
poor.

## Run it

Score one response:

```bash
python3 -m tamil_eval_scorer check --text "பருவமழை ரொம்ப முக்கியம். மழை வந்தா தான் பயிர் வளரும்."
```

That text is colloquial Tamil answering as if it were formal, so the
register score drops to 0 and the notes say why.

Score a batch and compare models:

```bash
python3 -m tamil_eval_scorer batch data/sample_responses.csv
python3 -m tamil_eval_scorer compare data/sample_responses.csv
python3 scripts/demo.py
```

Batch input is CSV or JSON with `id`, `model`, `prompt`,
`target_register` and `text` columns. Only `text` is required. Run
`python3 -m tamil_eval_scorer template` for a starter file, and
`validate` to check a file without scoring it. Output formats are
`text`, `md`, `csv` and `json`. Exit codes: 0 fine, 1 when a score
falls under `--min-score`, 2 for bad input, so it can sit in a script
or a CI step.

## Sample results

The sample file has 12 made up responses to the same 6 prompts, 6 from
model-a and 6 from model-b. I wrote model-a clean and model-b with the
faults above, so treat the gap as a demonstration, not a benchmark.

- model-a: overall 98.8, purity 98.3, register 100.0, fluency 97.5,
  correctness 100.0. Worst response a3 at 95.5, because it has three
  sentences and no connective. Its only Latin words are `lunch` and
  `OTP`, which is realistic code-switching, and the checker still
  counts them.
- model-b: overall 58.4, purity 61.5, register 18.3, fluency 62.5,
  correctness 98.3, with 8 Tanglish words and 41 English words.
- The Tanglish answer (b2) and the all-English answer (b5) both score
  32.0, poor. The colloquial answer to a formal prompt (b1) scores
  64.5, weak, with register at 0. The honorific mix (b3) scores 83.0,
  usable, and the note names the problem.
- The honest miss: b4 repeats two sentences word for word and still
  scores 78.0, usable. Repetition is flagged and fluency drops to
  60.0, but purity and correctness are perfect and register is neutral,
  so the average stays up. That is the limit of surface checks, stated
  plainly.

Full outputs are in `examples/`.

## Honest scope

This is a screening tool. It flags responses worth a human look; it
does not replace a Tamil reader. It does not check meaning, facts,
grammar beyond the character level, or the ல/ள/ழ and ண/ன/ந confusions
that need a dictionary. The marker lists in `lexicon.py` are small and
hand-written, so a colloquial form it has never seen will not be
counted. Fluency here means surface markers, not understanding. The
sample responses are made up by me, and no real model was measured.

## Tests

```bash
python3 -m unittest discover -s tests
```

50 tests passing. They cover script classification, invalid sequences,
register scoring in all three modes, Tanglish detection, repetition,
CSV and JSON loading with collected error messages, report formats and
the CLI exit codes.

## Layout

- `tamil_eval_scorer/text.py`: tokenising, script classes, invalid
  sequence and repetition checks.
- `tamil_eval_scorer/lexicon.py`: the formal, colloquial, connective
  and Tanglish word lists.
- `tamil_eval_scorer/scoring.py`: the four dimensions and the overall
  score.
- `tamil_eval_scorer/load.py`: CSV and JSON batch loading.
- `tamil_eval_scorer/report.py`: batch scores and model comparison.
- `tamil_eval_scorer/cli.py`: the command line.
- `data/sample_responses.csv`: 12 made up responses, 2 models, 6
  prompts.
- `examples/`: generated outputs from the sample file.
- `scripts/demo.py`: scores the sample and prints the comparison.

## Licence

MIT. See `LICENSE`.

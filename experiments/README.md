# Eidolon Experiments

This directory contains actual scientific experiments performed
with the Eidolon simulation.

The experiment engine lives in:

src/eidolon/experiments/

Do not put framework logic here.

Each experiment definition should describe:
- the scenario
- experimental conditions
- initialization mode
- metrics
- duration
- sampling policy

Execution is handled by the experiment runner.
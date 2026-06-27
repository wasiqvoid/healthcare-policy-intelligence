# Healthcare Policy Intelligence Tool — POC Demo
### Cotiviti Intern Assessment | Topic 3: Content Management in Health Care

## Overview

This Streamlit application demonstrates three AI-powered capabilities that address
Cotiviti's content management challenges in billing/coding policy, clinical practice
guidelines, and payer-provider contracts.

## Features

| Tab | Capability | Description |
|-----|-----------|-------------|
| Policy Diff Engine | Change Detection | Identifies and explains semantic changes between two versions of a billing or coverage policy |
| Rule Generator | Policy-to-Code Conversion | Converts plain-language policy text into structured JSON/YAML business rules for review |
| Contract Term Extractor | Contract Intelligence | Extracts key reimbursement terms, timely filing limits, and carve-outs from contract text |

## Setup

```bash
pip install streamlit anthropic
streamlit run poc_demo.py
```

Then enter your Anthropic API key in the sidebar.

## Alignment to Strategic Recommendations

This POC directly demonstrates capabilities described in the written report:

1. **Policy Diff Engine** → supports "LLM Policy Ingestion & Change Detection Engine" (Recommendation 1)
2. **Rule Generator** → supports "Natural-Language-to-Rules Conversion Layer" (Recommendation 2)
3. **Contract Term Extractor** → supports "Payer-Provider Contract Intelligence Module" (Recommendation 3)

## Tech Stack

- Python 3.10+
- [Anthropic Python SDK](https://github.com/anthropic-ai/anthropic-sdk-python)
- [Streamlit](https://streamlit.io/)
- Claude claude-sonnet-4-6 (claude-sonnet-4-6)

## Notes

- This is a proof-of-concept only. No PHI should be entered.
- All AI-generated rules and analysis require clinical and compliance review before use.
- A production implementation would include: HIPAA-compliant data handling, fine-tuned
  domain models, human-in-the-loop review workflows, and full audit logging.

## Citation

Built for: Cotiviti Intern Assessment, June 2025  
Topic: Content Management in Health Care  
Author: [Your Name]
# healthcare-policy-intelligence

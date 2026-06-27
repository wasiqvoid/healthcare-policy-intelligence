"""
Healthcare Policy Intelligence Tool — Cotiviti Intern Assessment POC
Topic 3: Content Management in Health Care

This Streamlit application demonstrates three key capabilities:
  1. Policy Diff Engine     — Semantic comparison of two policy document versions
  2. Rule Generator         — Converts policy text to structured business rule JSON
  3. Contract Term Extractor — Pulls key terms from payer-provider contract text

Requirements:
    pip install streamlit anthropic

Run:
    streamlit run poc_demo.py
"""

import streamlit as st
import anthropic
import json
import re

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Healthcare Policy Intelligence Tool",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1B2A4A 0%, #0F7173 100%);
        padding: 1.5rem 2rem;
        border-radius: 10px;
        margin-bottom: 1.5rem;
        color: white;
    }
    .main-header h1 { color: white; margin: 0; font-size: 1.8rem; }
    .main-header p  { color: #CADCFC; margin: 0.3rem 0 0; font-size: 0.95rem; }
    .feature-card {
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin-bottom: 1rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    }
    .result-box {
        background: #F4F7FA;
        border-left: 4px solid #0F7173;
        border-radius: 0 8px 8px 0;
        padding: 1rem 1.2rem;
        margin-top: 0.8rem;
    }
    .badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 0.4rem;
    }
    .badge-add   { background: #D1FAE5; color: #065F46; }
    .badge-remove { background: #FEE2E2; color: #991B1B; }
    .badge-change { background: #FEF3C7; color: #92400E; }
    .cotiviti-footer {
        text-align: center;
        color: #94A3B8;
        font-size: 0.8rem;
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid #E2E8F0;
    }
</style>
""", unsafe_allow_html=True)

# ─── Header ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🏥 Healthcare Policy Intelligence Tool</h1>
    <p>Cotiviti Intern Assessment · Topic 3: Content Management in Health Care · Powered by Claude AI</p>
</div>
""", unsafe_allow_html=True)

# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    api_key = st.text_input("Anthropic API Key", type="password",
                             help="Enter your Anthropic API key. Keys are never stored.")
    st.markdown("---")
    st.markdown("### 📌 About This POC")
    st.markdown("""
This tool demonstrates three AI-powered capabilities relevant to Cotiviti's content management challenges:

**1. Policy Diff Engine**
Detects and explains semantic changes between two versions of a billing/coverage policy.

**2. Rule Generator**
Converts plain-language policy text into structured JSON business rules ready for review and activation.

**3. Contract Term Extractor**
Pulls key reimbursement terms from payer-provider contract language.

---
**Tech stack:** Python · Anthropic Claude API · Streamlit

**Source:** Cotiviti Intern Assessment, June 2025
    """)
    st.markdown("---")
    st.caption("⚠️ Demo only. Not for production use. PHI should never be entered.")

# ─── Tab Layout ──────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📄 Policy Diff Engine", "⚙️ Rule Generator", "📋 Contract Term Extractor"])

def get_client():
    key = api_key.strip()
    if not key:
        st.error("Please enter your Anthropic API key in the sidebar.")
        return None
    return anthropic.Anthropic(api_key=key)


# ════════════════════════════════════════════════════════════════════════════
# TAB 1: POLICY DIFF ENGINE
# ════════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown("### Policy Diff Engine")
    st.markdown("Paste two versions of a billing or coverage policy. The AI will identify and explain material semantic changes.")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Version A (Original)**")
        policy_v1 = st.text_area(
            "policy_v1",
            label_visibility="collapsed",
            height=240,
            placeholder="""Example:\nCoverage is provided for medically necessary MRI of the lumbar spine for patients with acute low back pain lasting more than 6 weeks that has not responded to conservative therapy. Prior authorization is required for all outpatient MRI studies. Benefit limit: 2 MRIs per calendar year.""",
            key="policy_v1"
        )
    with col2:
        st.markdown("**Version B (Updated)**")
        policy_v2 = st.text_area(
            "policy_v2",
            label_visibility="collapsed",
            height=240,
            placeholder="""Example:\nCoverage is provided for medically necessary MRI of the lumbar or cervical spine for patients with acute or subacute low back or neck pain lasting more than 4 weeks that has not responded to conservative therapy. Prior authorization is required for all outpatient MRI studies valued above $500. Benefit limit: 3 MRIs per calendar year.""",
            key="policy_v2"
        )

    if st.button("🔍 Analyze Policy Changes", type="primary", key="diff_btn"):
        if not policy_v1.strip() or not policy_v2.strip():
            st.warning("Please enter text in both policy fields.")
        else:
            client = get_client()
            if client:
                with st.spinner("Analyzing policy changes with Claude..."):
                    prompt = f"""You are a healthcare policy analyst. Compare these two versions of a billing or coverage policy and identify all material semantic changes. Be precise and clinically accurate.

VERSION A (Original):
{policy_v1}

VERSION B (Updated):
{policy_v2}

Respond ONLY with a JSON object in this exact format (no preamble, no markdown fences):
{{
  "summary": "One sentence summary of what changed overall",
  "changes": [
    {{
      "type": "ADDITION" | "REMOVAL" | "MODIFICATION",
      "category": "Coverage Criteria" | "Prior Authorization" | "Benefit Limits" | "Coding" | "Other",
      "description": "Clear explanation of what changed",
      "clinical_impact": "Impact on patients or providers",
      "payment_impact": "Impact on claims payment or reimbursement"
    }}
  ],
  "risk_flags": ["List any compliance or audit risks introduced by these changes"]
}}"""

                    response = client.messages.create(
                        model="claude-sonnet-4-6",
                        max_tokens=1500,
                        messages=[{"role": "user", "content": prompt}]
                    )
                    raw = response.content[0].text.strip()
                    # strip possible markdown fences
                    raw = re.sub(r"^```json\s*", "", raw)
                    raw = re.sub(r"\s*```$", "", raw)
                    try:
                        result = json.loads(raw)
                        st.success(f"**Summary:** {result.get('summary', '')}")

                        changes = result.get("changes", [])
                        st.markdown(f"**{len(changes)} material change(s) detected:**")
                        for i, ch in enumerate(changes):
                            badge_cls = {"ADDITION": "badge-add", "REMOVAL": "badge-remove", "MODIFICATION": "badge-change"}.get(ch.get("type", ""), "badge-change")
                            with st.expander(f"Change {i+1}: {ch.get('category', '')} — {ch.get('type', '')}"):
                                st.markdown(f'<span class="badge {badge_cls}">{ch.get("type", "")}</span><strong>{ch.get("category", "")}</strong>', unsafe_allow_html=True)
                                st.markdown(f"**What changed:** {ch.get('description', '')}")
                                st.markdown(f"**Clinical impact:** {ch.get('clinical_impact', '')}")
                                st.markdown(f"**Payment impact:** {ch.get('payment_impact', '')}")

                        flags = result.get("risk_flags", [])
                        if flags:
                            st.markdown("**⚠️ Risk Flags:**")
                            for f in flags:
                                st.markdown(f"- {f}")
                    except json.JSONDecodeError:
                        st.markdown("**Analysis Result:**")
                        st.markdown(raw)


# ════════════════════════════════════════════════════════════════════════════
# TAB 2: RULE GENERATOR
# ════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("### Natural-Language-to-Rules Generator")
    st.markdown("Paste billing policy text and the AI will generate candidate structured business rules for human review.")

    rule_format = st.selectbox("Output format", ["JSON Business Rule", "YAML Rule", "Plain-English Summary + JSON"], key="rule_format")

    policy_text = st.text_area(
        "Policy Text",
        height=200,
        placeholder="""Example:\nDiagnostic imaging for patients with chronic knee pain is covered when: (1) the patient has experienced symptoms for at least 8 weeks, (2) conservative treatment including physical therapy for a minimum of 4 weeks has been attempted, and (3) plain film X-rays have been obtained. Prior authorization is required. CPT codes 73721 and 73723 apply. Limit: 1 MRI per affected joint per 12-month period.""",
        key="policy_text"
    )

    if st.button("⚙️ Generate Rule", type="primary", key="rule_btn"):
        if not policy_text.strip():
            st.warning("Please enter policy text.")
        else:
            client = get_client()
            if client:
                with st.spinner("Generating business rule with Claude..."):
                    format_instruction = {
                        "JSON Business Rule": "a JSON business rule object",
                        "YAML Rule": "a YAML rule definition",
                        "Plain-English Summary + JSON": "a plain-English summary paragraph followed by a JSON rule object"
                    }[rule_format]

                    prompt = f"""You are a healthcare payment policy engineer at a payer organization. Convert the following policy text into {format_instruction} that could be implemented in a claims adjudication rules engine.

POLICY TEXT:
{policy_text}

For JSON output, include these fields where applicable:
- rule_id (generate a plausible ID like "DX-IMAGING-KNEE-001")
- rule_name
- effective_date (use "TBD")
- applicable_codes (CPT, ICD-10, HCPCS)
- coverage_criteria (list of conditions that must ALL be met)
- exclusions (list)
- prior_auth_required (boolean)
- benefit_limits (object)
- action (ALLOW | DENY | PEND_FOR_REVIEW)
- confidence_score (0.0–1.0, your confidence in the extraction)
- notes (any ambiguities or assumptions made)

Respond ONLY with the rule — no preamble, no markdown fences around the entire response (you may use code blocks inside if doing Plain-English + JSON)."""

                    response = client.messages.create(
                        model="claude-sonnet-4-6",
                        max_tokens=1500,
                        messages=[{"role": "user", "content": prompt}]
                    )
                    raw = response.content[0].text.strip()

                    st.markdown("**Generated Rule (pending human review):**")
                    st.markdown('<div class="result-box">', unsafe_allow_html=True)

                    if rule_format in ["JSON Business Rule", "YAML Rule"]:
                        lang = "json" if "JSON" in rule_format else "yaml"
                        clean = re.sub(r"^```\w*\s*", "", raw)
                        clean = re.sub(r"\s*```$", "", clean)
                        st.code(clean, language=lang)
                    else:
                        st.markdown(raw)

                    st.markdown('</div>', unsafe_allow_html=True)
                    st.info("ℹ️ All generated rules require clinical and compliance review before activation. AI output should be treated as a draft, not a final rule.")


# ════════════════════════════════════════════════════════════════════════════
# TAB 3: CONTRACT TERM EXTRACTOR
# ════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("### Payer-Provider Contract Term Extractor")
    st.markdown("Paste a section of a payer-provider contract and the AI will extract key reimbursement and administrative terms.")

    contract_text = st.text_area(
        "Contract Text",
        height=220,
        placeholder="""Example:\nThe Payer agrees to reimburse the Provider for covered Professional Services at rates equal to 115% of the Medicare Physician Fee Schedule (MPFS) for the applicable calendar year for services rendered in the outpatient setting. Inpatient facility services shall be reimbursed at 88% of submitted charges, not to exceed the applicable DRG-based rate. Claims must be submitted within 180 days of the date of service. The timely filing deadline for corrected claims is 90 days from the date of the original remittance advice. Carve-outs: Oncology infusion services (J-codes) shall be reimbursed at AWP minus 15% plus a $15 administration fee per encounter. The parties agree that this agreement supersedes all prior contracts between the parties and shall remain in effect for an initial term of 24 months commencing January 1, 2025.""",
        key="contract_text"
    )

    if st.button("📋 Extract Contract Terms", type="primary", key="contract_btn"):
        if not contract_text.strip():
            st.warning("Please enter contract text.")
        else:
            client = get_client()
            if client:
                with st.spinner("Extracting contract terms with Claude..."):
                    prompt = f"""You are a healthcare contract analyst. Extract and structure all key reimbursement and administrative terms from the following payer-provider contract excerpt.

CONTRACT TEXT:
{contract_text}

Respond ONLY with a JSON object in this exact format (no preamble, no markdown fences):
{{
  "reimbursement_terms": [
    {{
      "service_category": "e.g. Outpatient Professional",
      "rate_basis": "e.g. 115% of MPFS",
      "notes": "any conditions or caveats"
    }}
  ],
  "timely_filing": {{
    "original_claims_days": number or null,
    "corrected_claims_days": number or null,
    "reference_date": "e.g. date of service"
  }},
  "carve_outs": [
    {{
      "service": "description",
      "rate": "rate description"
    }}
  ],
  "contract_term": {{
    "duration_months": number or null,
    "start_date": "string or null",
    "auto_renew": null
  }},
  "flags": ["List any unusual terms, missing standard clauses, or potential risks"]
}}"""

                    response = client.messages.create(
                        model="claude-sonnet-4-6",
                        max_tokens=1200,
                        messages=[{"role": "user", "content": prompt}]
                    )
                    raw = response.content[0].text.strip()
                    raw = re.sub(r"^```json\s*", "", raw)
                    raw = re.sub(r"\s*```$", "", raw)

                    try:
                        result = json.loads(raw)

                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.markdown("#### 💰 Reimbursement Terms")
                            for rt in result.get("reimbursement_terms", []):
                                with st.expander(rt.get("service_category", "Service")):
                                    st.markdown(f"**Rate:** {rt.get('rate_basis', 'N/A')}")
                                    if rt.get("notes"):
                                        st.markdown(f"**Notes:** {rt.get('notes')}")

                            st.markdown("#### ⏱️ Timely Filing")
                            tf = result.get("timely_filing", {})
                            st.markdown(f"- Original claims: **{tf.get('original_claims_days', 'N/A')} days** from {tf.get('reference_date', '')}")
                            st.markdown(f"- Corrected claims: **{tf.get('corrected_claims_days', 'N/A')} days**")

                        with col_b:
                            st.markdown("#### 🔖 Carve-Outs")
                            carve = result.get("carve_outs", [])
                            if carve:
                                for co in carve:
                                    st.markdown(f"- **{co.get('service', '')}:** {co.get('rate', '')}")
                            else:
                                st.markdown("_None identified_")

                            st.markdown("#### 📅 Contract Term")
                            ct = result.get("contract_term", {})
                            st.markdown(f"- Duration: **{ct.get('duration_months', 'N/A')} months**")
                            st.markdown(f"- Start: **{ct.get('start_date', 'N/A')}**")

                        flags = result.get("flags", [])
                        if flags:
                            st.markdown("#### ⚠️ Flags & Risks")
                            for f in flags:
                                st.warning(f)

                    except json.JSONDecodeError:
                        st.markdown("**Extracted Terms:**")
                        st.markdown(raw)

# ─── Footer ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="cotiviti-footer">
    Healthcare Policy Intelligence Tool · Cotiviti Intern Assessment · Topic 3: Content Management in Health Care<br>
    Built with Python · Anthropic Claude API · Streamlit · June 2025
</div>
""", unsafe_allow_html=True)

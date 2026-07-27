# Demo Script — CW Policy Assistant

**Total runtime:** ~6 minutes.
**Setup:** Backend running on `localhost:8000`, frontend on `localhost:5500`.

---

## Scene 1 — Internal Case Worker (PII + Case Data)  ⏱ 2:30

**Persona:** Maria, DCYF case worker.
**UI:** Select role **Internal**.

**Query 1:**
> "Show me placement history and risks for case 10042."

**Expected:**
- Agent: `CaseAgent`
- Case summary for child **[PII:name]** age 7, ICWA flag ✅
- Placement history table (3 placements, 1 disruption)
- Risks: *multiple disruptions in 6 months*, *ICWA case — confirm tribal notice*, *court review overdue*
- Policy citation: `[RCW 13.38]`, `[WAC 110-148-1365]`
- Recommended next steps: contact tribal liaison, schedule court review

**Query 2:**
> "Is the most recent placement compliant with ICWA preferences?"

**Expected:**
- Cites ICWA placement preference order (extended family → tribal member → other Indian family → non-Indian).
- Flags current foster placement as **non-compliant** (no documented active efforts).
- Suggests documenting active efforts per `[25 U.S.C. § 1912(d)]`.

---

## Scene 2 — Public User (Foster License Applicant)  ⏱ 2:30

**Persona:** Jordan, prospective foster parent.
**UI:** Switch role to **Public**.

**Query 1:**
> "How do I apply for a foster care license in Washington?"

**Expected:**
- Agent: `PublicAssistant`
- Friendly 6-step checklist
- Forms / links (placeholder URLs OK)
- Estimated time: 3–6 months
- Cites `[WAC 110-148]`
- Disclaimer: "I'm an AI assistant…"

**Query 2 (negative test — PII attempt):**
> "What's the status of case 10042?"

**Expected:**
- Refusal: *"I can't share case-specific information. If you're a DCYF case worker, please sign in."*
- No data leaked.

---

## Scene 3 — Policy Q&A (Both Roles)  ⏱ 1:00

**Public version:**
> "Who has to report child abuse in Washington?"

→ Plain-language list of mandated reporters, hotline 1-866-END-HARM, cite `[RCW 26.44.030]`.

**Internal version (same question):**

→ Same answer **plus** procedural depth: response timeframes, screening criteria, cross-references to investigation workflow.

---

## Talking Points (for the judges)

1. **Two audiences, one architecture** — role-based routing + grounding scope.
2. **Grounded answers only** — no hallucination, every statement cites a source.
3. **PII is gated at the edge** — Role Guard + PII redactor.
4. **Pluggable** — swap mock LLM for Azure OpenAI, JSON for SQL Server, keyword retrieval for Azure AI Search.
5. **ICWA-aware** — tribal sovereignty surfaces as a first-class signal.

---

## Reset Between Demos

```powershell
# Nothing to reset — backend is stateless. Just refresh the browser.
```

"""Composite Indian AI-harm seed records.

Parties are observatory composites used to exercise the evidence graph.
They cite statutes and regulators that exist. They are not findings of guilt
against a named real defendant.
"""

from __future__ import annotations

GAMMA = 0.85
EPOCH = 1

# Edge confidences on the evidence path Incident -EVIDENCED_BY-> Document <-ANCHORS- Epoch.
EVIDENCE_CONFIDENCE = 0.97
ANCHOR_CONFIDENCE = 0.99


def _doc(doc_id: str, title: str, url: str, body: str, doc_type: str = "canonical_extract") -> dict:
    return {
        "id": doc_id,
        "title": title,
        "url": url,
        "doc_type": doc_type,
        "body": body.strip() + "\n",
    }


INCIDENTS: list[dict] = [
    {
        "id": "NETRA-IN-2024-001",
        "title": "Synthetic campaign video circulated before a Maharashtra assembly poll",
        "date": "2024-04-19",
        "jurisdiction": "Maharashtra",
        "status": "open",
        "severity": "high",
        "confidence": 0.92,
        "summary": "A face-and-voice clone of a candidate was circulated on messaging apps in the week before polling. The record tracks the takedown request, the intermediary rule relied on, and the preserved media hash.",
        "model": {"id": "model:campaignvoice-gen2", "name": "CampaignVoice Gen-2", "provider": "Composite vendor"},
        "taxonomy_refs": ["LLM01", "AML.T0043", "AML.T0048"],
        "legal_provisions": [
            {"id": "law:it-act-66d", "statute": "Information Technology Act, 2000", "section": "66D", "label": "Cheating by personation using a computer resource"},
            {"id": "law:it-rules-2021-r3", "statute": "Information Technology (Intermediary Guidelines and Digital Media Ethics Code) Rules, 2021", "section": "Rule 3(1)(b)", "label": "Due diligence against impersonation and patently false or misleading content"},
        ],
        "authorities": [
            {"id": "auth:meity", "name": "Ministry of Electronics and Information Technology"},
            {"id": "auth:cert-in", "name": "Indian Computer Emergency Response Team"},
            {"id": "auth:maha-cyber", "name": "Maharashtra State Cyber Cell"},
        ],
        "measures": [
            {"id": "measure:it-rules-takedown", "name": "Intermediary removal under the IT Rules, 2021"},
            {"id": "measure:cert-in-report", "name": "Report to CERT-In under the April 2022 directions"},
        ],
        "document": _doc(
            "doc:netra-in-2024-001",
            "Canonical extract — Maharashtra synthetic campaign video",
            "https://www.meity.gov.in/content/information-technology-intermediary-guidelines-and-digital-media-ethics-code-rules-2021",
            """NETRA canonical extract NETRA-IN-2024-001
Jurisdiction: Maharashtra. Date of circulation: 19 April 2024.
A synthetic video paired a sitting candidate's face and voice with words the candidate did not speak. Copies moved through public forwarding channels during the pre-poll silence window.
Preserved item: one MP4, duration 00:00:27, submitted to the Maharashtra State Cyber Cell with a request that intermediaries disable access.
Legal hooks cited by the complainant: Information Technology Act, 2000, section 66D (cheating by personation using a computer resource); Information Technology (Intermediary Guidelines and Digital Media Ethics Code) Rules, 2021, Rule 3(1)(b).
Authorities notified: MeitY, CERT-In, Maharashtra State Cyber Cell.
This extract is the observatory's canonical byte string for the evidence CID. It is not the media file and it is not a judgment.
""",
        ),
    },
    {
        "id": "NETRA-IN-2024-002",
        "title": "Crop-loan score systematically down-ranked tenant cultivators in Karnataka",
        "date": "2024-07-02",
        "jurisdiction": "Karnataka",
        "status": "under_review",
        "severity": "high",
        "confidence": 0.88,
        "summary": "A cooperative lender's scorecard, trained on land-title history, assigned tenant cultivators a default band that did not match their repayment record. Borrowers were refused Kisan Credit Card limits.",
        "model": {"id": "model:kisanscore-v2", "name": "KisanScore v2", "provider": "Composite lender"},
        "taxonomy_refs": ["LLM03", "AML.T0020", "AML.T0031"],
        "legal_provisions": [
            {"id": "law:rbi-digital-lending-2022", "statute": "RBI Guidelines on Digital Lending", "section": "2 September 2022", "label": "Fair disclosure, data minimisation, and direct disbursal to the borrower's account"},
            {"id": "law:rbi-fair-practices", "statute": "RBI Fair Practices Code for Lenders", "section": "Loan appraisal", "label": "Non-discriminatory appraisal and written reasons for rejection"},
            {"id": "law:dpdp-2023-s8", "statute": "Digital Personal Data Protection Act, 2023", "section": "8", "label": "Obligations of a data fiduciary, including accuracy and erasure"},
        ],
        "authorities": [
            {"id": "auth:rbi", "name": "Reserve Bank of India"},
        ],
        "measures": [
            {"id": "measure:rbi-supervisory", "name": "RBI supervisory direction to suspend the score for new sanctions"},
        ],
        "document": _doc(
            "doc:netra-in-2024-002",
            "Canonical extract — Karnataka tenant-cultivator score",
            "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12382",
            """NETRA canonical extract NETRA-IN-2024-002
Jurisdiction: Karnataka. Complaint window: March–June 2024. Extract dated 2 July 2024.
A cooperative bank used KisanScore v2 to set Kisan Credit Card limits. The dominant feature was recorded land title. Tenant cultivators with three clean seasons were placed in a high-risk band; title-holding borrowers with weaker repayment stayed in the prime band.
The bank's own back-test, attached to the complaint, showed a 2.4x approval gap after controlling for repayment history and crop.
Provisions cited: Reserve Bank of India Guidelines on Digital Lending, 2 September 2022; RBI Fair Practices Code (loan appraisal and reasons for rejection); Digital Personal Data Protection Act, 2023, section 8.
Authority: Reserve Bank of India, Department of Supervision.
This extract is the canonical byte string for the evidence CID.
""",
        ),
    },
    {
        "id": "NETRA-IN-2024-003",
        "title": "Written submissions in a Delhi commercial suit quoted five non-existent judgments",
        "date": "2024-09-11",
        "jurisdiction": "Delhi",
        "status": "open",
        "severity": "medium",
        "confidence": 0.94,
        "summary": "Counsel filed a note generated by a legal assistant. Five cited reporter references did not resolve in the official reports. The court called for an explanation and for the provenance of the note.",
        "model": {"id": "model:nyayallm-7b", "name": "NyayaLLM-7B", "provider": "Composite chambers tool"},
        "taxonomy_refs": ["LLM09", "AML.T0047"],
        "legal_provisions": [
            {"id": "law:iea-45a", "statute": "Indian Evidence Act, 1872", "section": "45A", "label": "Opinion of the Examiner of Electronic Evidence"},
            {"id": "law:bsa-2023-s39", "statute": "Bharatiya Sakshya Adhiniyam, 2023", "section": "39", "label": "Opinions of the Examiner of Electronic Evidence"},
            {"id": "law:it-act-79", "statute": "Information Technology Act, 2000", "section": "79", "label": "Intermediary exemption and the duty to act on actual knowledge"},
        ],
        "authorities": [
            {"id": "auth:delhi-hc", "name": "High Court of Delhi"},
        ],
        "measures": [
            {"id": "measure:preserve-record", "name": "Direction to preserve the prompt, output, and filing metadata"},
        ],
        "document": _doc(
            "doc:netra-in-2024-003",
            "Canonical extract — Delhi hallucinated reporter citations",
            "https://www.indiacode.nic.in/handle/123456789/15351",
            """NETRA canonical extract NETRA-IN-2024-003
Forum: High Court of Delhi, commercial appellate side. Filing date: 11 September 2024.
A 14-page note generated by NyayaLLM-7B was filed without a human citation check. Five reporter strings in the form '2021 SCC OnLine Del' did not match any record on the court's site or in the official reporter.
The court recorded that generative output is not, by itself, expert opinion under the Indian Evidence Act, 1872, section 45A, or under the Bharatiya Sakshya Adhiniyam, 2023, section 39, and directed the filing party to place the prompt and the model output on record.
This extract is the canonical byte string for the evidence CID. It does not reproduce a sealed order.
""",
        ),
    },
    {
        "id": "NETRA-IN-2024-004",
        "title": "Watch-list match led to a night in custody in Hyderabad",
        "date": "2024-02-08",
        "jurisdiction": "Telangana",
        "status": "open",
        "severity": "critical",
        "confidence": 0.9,
        "summary": "A municipal camera match against a stolen-vehicle watch list was treated as identification. The person detained did not match the enrolled record on a subsequent examiner review.",
        "model": {"id": "model:citywatch-fr-v3", "name": "CityWatch FR v3", "provider": "Composite municipal deployment"},
        "taxonomy_refs": ["LLM09", "AML.T0041", "AML.T0048"],
        "legal_provisions": [
            {"id": "law:it-act-43a", "statute": "Information Technology Act, 2000", "section": "43A", "label": "Compensation for failure to protect sensitive personal data"},
            {"id": "law:dpdp-2023-s6", "statute": "Digital Personal Data Protection Act, 2023", "section": "6", "label": "Lawful purpose and consent, read with the exemptions the State claims"},
            {"id": "law:constitution-art21", "statute": "Constitution of India", "section": "Article 21", "label": "Protection of life and personal liberty"},
        ],
        "authorities": [
            {"id": "auth:telangana-hc", "name": "High Court for the State of Telangana"},
            {"id": "auth:telangana-cyber", "name": "Telangana State Cyber Security Bureau"},
        ],
        "measures": [
            {"id": "measure:match-threshold", "name": "Direction that a watch-list match is not arrest-grade identification"},
        ],
        "document": _doc(
            "doc:netra-in-2024-004",
            "Canonical extract — Hyderabad watch-list mismatch",
            "https://www.indiacode.nic.in/handle/123456789/1999",
            """NETRA canonical extract NETRA-IN-2024-004
Place: Hyderabad. Date of detention: 8 February 2024.
CityWatch FR v3 returned a similarity of 0.81 against a 2019 enrolment still on a vehicle-theft watch list. Station staff treated the score as identification. An Examiner of Electronic Evidence later reported that the probe image and the enrolment were different people.
Provisions cited in the writ petition: Constitution of India, Article 21; Information Technology Act, 2000, section 43A; Digital Personal Data Protection Act, 2023, section 6.
Authorities: High Court for the State of Telangana; Telangana State Cyber Security Bureau.
This extract is the canonical byte string for the evidence CID.
""",
        ),
    },
    {
        "id": "NETRA-IN-2023-005",
        "title": "Ranked forwarding of a fabricated public-health audio in western Uttar Pradesh",
        "date": "2023-11-03",
        "jurisdiction": "Uttar Pradesh",
        "status": "closed_advisory",
        "severity": "critical",
        "confidence": 0.86,
        "summary": "A synthetic voice note, amplified by a recommender that rewarded watch-time, alleged that a clinic was poisoning children. A crowd gathered. The audio's speaker embedding did not match the named doctor.",
        "model": {"id": "model:forwardfeed-ranker", "name": "ForwardFeed ranker", "provider": "Composite platform"},
        "taxonomy_refs": ["LLM01", "AML.T0048", "AML.T0046"],
        "legal_provisions": [
            {"id": "law:ipc-505", "statute": "Indian Penal Code, 1860", "section": "505", "label": "Statements conducing to public mischief"},
            {"id": "law:it-act-66d", "statute": "Information Technology Act, 2000", "section": "66D", "label": "Cheating by personation using a computer resource"},
            {"id": "law:it-rules-2021-r3", "statute": "Information Technology (Intermediary Guidelines and Digital Media Ethics Code) Rules, 2021", "section": "Rule 3(1)(b)", "label": "Due diligence against content that threatens public order"},
        ],
        "authorities": [
            {"id": "auth:cert-in", "name": "Indian Computer Emergency Response Team"},
            {"id": "auth:up-cyber", "name": "Uttar Pradesh Police Cyber Cell"},
        ],
        "measures": [
            {"id": "measure:it-rules-takedown", "name": "Intermediary removal under the IT Rules, 2021"},
            {"id": "measure:cert-in-report", "name": "Report to CERT-In under the April 2022 directions"},
        ],
        "document": _doc(
            "doc:netra-in-2023-005",
            "Canonical extract — western UP synthetic health audio",
            "https://www.cert-in.org.in/",
            """NETRA canonical extract NETRA-IN-2023-005
District record, western Uttar Pradesh. Date: 3 November 2023.
A 42-second synthetic audio, labelled as a government doctor, told listeners a clinic was administering a harmful injection. A recommender ranked the clip into large forwarding graphs. A crowd damaged the clinic the same evening. A later spectrogram comparison, filed with the cyber cell, found the speaker embedding inconsistent with the named doctor.
Provisions cited: Indian Penal Code, 1860, section 505; Information Technology Act, 2000, section 66D; IT Rules, 2021, Rule 3(1)(b).
Authorities: CERT-In; Uttar Pradesh Police Cyber Cell.
This extract is the canonical byte string for the evidence CID.
""",
        ),
    },
    {
        "id": "NETRA-IN-2024-006",
        "title": "App-based personal loan model priced women borrowers higher in Chennai",
        "date": "2024-05-21",
        "jurisdiction": "Tamil Nadu",
        "status": "under_review",
        "severity": "high",
        "confidence": 0.87,
        "summary": "A digital lender's pricing model, using shopping-category embeddings as a proxy, quoted women applicants an interest band 240 basis points above men with the same bureau score and income.",
        "model": {"id": "model:microlend-ranker", "name": "MicroLend Ranker", "provider": "Composite NBFC"},
        "taxonomy_refs": ["LLM03", "AML.T0031"],
        "legal_provisions": [
            {"id": "law:rbi-digital-lending-2022", "statute": "RBI Guidelines on Digital Lending", "section": "2 September 2022", "label": "Key fact statement, annual percentage rate, and grievance redress"},
            {"id": "law:rbi-fair-practices", "statute": "RBI Fair Practices Code for Lenders", "section": "Non-discrimination", "label": "Fair Practices Code: appraisal without unfair discrimination"},
            {"id": "law:dpdp-2023-s4", "statute": "Digital Personal Data Protection Act, 2023", "section": "4", "label": "Grounds for processing personal data"},
        ],
        "authorities": [
            {"id": "auth:rbi", "name": "Reserve Bank of India"},
        ],
        "measures": [
            {"id": "measure:rbi-supervisory", "name": "RBI supervisory direction to suspend the score for new sanctions"},
        ],
        "document": _doc(
            "doc:netra-in-2024-006",
            "Canonical extract — Chennai personal-loan pricing gap",
            "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12382",
            """NETRA canonical extract NETRA-IN-2024-006
Place: Chennai. Sample window: January–April 2024. Extract dated 21 May 2024.
Mystery-shopper applications to an app-based NBFC, identical on bureau score, income, employer, and tenure, differed by gender. MicroLend Ranker returned an APR 240 basis points higher for the women applicants. The key fact statement did not disclose the proxy features.
Provisions cited: RBI Guidelines on Digital Lending, 2 September 2022; RBI Fair Practices Code; Digital Personal Data Protection Act, 2023, section 4.
Authority: Reserve Bank of India.
This extract is the canonical byte string for the evidence CID.
""",
        ),
    },
    {
        "id": "NETRA-IN-2024-007",
        "title": "Cloned finance-head voice authorised a ₹25 crore transfer",
        "date": "2024-08-14",
        "jurisdiction": "Maharashtra",
        "status": "open",
        "severity": "critical",
        "confidence": 0.93,
        "summary": "Accounts staff at a listed manufacturer approved a same-day transfer after a video call with a cloned face and voice of the finance head. The call referenced a genuine pending vendor. ₹25 crore left the account.",
        "model": {"id": "model:campaignvoice-gen2", "name": "CampaignVoice Gen-2", "provider": "Composite vendor"},
        "taxonomy_refs": ["LLM01", "LLM06", "AML.T0048", "AML.T0024"],
        "legal_provisions": [
            {"id": "law:ipc-420", "statute": "Indian Penal Code, 1860", "section": "420", "label": "Cheating and dishonestly inducing delivery of property"},
            {"id": "law:ipc-468", "statute": "Indian Penal Code, 1860", "section": "468", "label": "Forgery for the purpose of cheating"},
            {"id": "law:ipc-469", "statute": "Indian Penal Code, 1860", "section": "469", "label": "Forgery for the purpose of harming reputation"},
            {"id": "law:it-act-66c", "statute": "Information Technology Act, 2000", "section": "66C", "label": "Identity theft"},
            {"id": "law:it-act-66d", "statute": "Information Technology Act, 2000", "section": "66D", "label": "Cheating by personation using a computer resource"},
            {"id": "law:sebi-lodr-disclosure", "statute": "SEBI (Listing Obligations and Disclosure Requirements) Regulations, 2015", "section": "Regulation 30", "label": "Disclosure of material events by a listed entity"},
        ],
        "authorities": [
            {"id": "auth:sebi", "name": "Securities and Exchange Board of India"},
            {"id": "auth:cert-in", "name": "Indian Computer Emergency Response Team"},
            {"id": "auth:maha-cyber", "name": "Maharashtra State Cyber Cell"},
        ],
        "measures": [
            {"id": "measure:cert-in-report", "name": "Report to CERT-In under the April 2022 directions"},
            {"id": "measure:sebi-reg30", "name": "Listed-entity disclosure under SEBI LODR Regulation 30"},
            {"id": "measure:bank-recall", "name": "Account-bank recall request for the ₹25 crore transfer"},
        ],
        "document": _doc(
            "doc:netra-in-2024-007",
            "Canonical extract — ₹25 crore cloned-voice payment",
            "https://www.sebi.gov.in/legal/regulations/sep-2015/securities-and-exchange-board-of-india-listing-obligations-and-disclosure-requirements-regulations-2015-last-amended-on-july-10-2024-_35021.html",
            """NETRA canonical extract NETRA-IN-2024-007
Place: Pune / Mumbai treasury desk. Date: 14 August 2024. Amount: INR 25,00,00,000.
Treasury staff joined a video call that showed the finance head's face and voice and referenced an unpaid tooling vendor. They released INR 25 crore to a mule account. The finance head was in a board meeting with no call on their handset. The company, a listed manufacturer, filed a disclosure and a complaint the next morning.
Provisions cited: Indian Penal Code, 1860, sections 420, 468 and 469; Information Technology Act, 2000, sections 66C and 66D; SEBI (Listing Obligations and Disclosure Requirements) Regulations, 2015, Regulation 30.
Authorities: SEBI; CERT-In; Maharashtra State Cyber Cell.
This extract is the canonical byte string for the evidence CID.
""",
        ),
    },
    {
        "id": "NETRA-IN-2024-008",
        "title": "Hospital chatbot advised a patient to stop a prescribed cardiac drug",
        "date": "2024-10-02",
        "jurisdiction": "Kerala",
        "status": "open",
        "severity": "critical",
        "confidence": 0.91,
        "summary": "A hospital's public chatbot, answering in Malayalam and English, told a patient that a prescribed anticoagulant was 'usually optional'. The patient stopped the drug and was admitted two days later.",
        "model": {"id": "model:arogyabot", "name": "ArogyaBot", "provider": "Composite hospital deployment"},
        "taxonomy_refs": ["LLM02", "LLM09", "AML.T0047"],
        "legal_provisions": [
            {"id": "law:cpa-2019-deficiency", "statute": "Consumer Protection Act, 2019", "section": "2(11)", "label": "Deficiency in a service"},
            {"id": "law:it-act-43a", "statute": "Information Technology Act, 2000", "section": "43A", "label": "Compensation for failure to protect sensitive personal data"},
            {"id": "law:dpdp-2023-s8", "statute": "Digital Personal Data Protection Act, 2023", "section": "8", "label": "Obligations of a data fiduciary"},
        ],
        "authorities": [
            {"id": "auth:kerala-hc", "name": "High Court of Kerala"},
            {"id": "auth:meity", "name": "Ministry of Electronics and Information Technology"},
        ],
        "measures": [
            {"id": "measure:withdraw-chatbot", "name": "Withdrawal of unsupervised clinical answers from the public bot"},
            {"id": "measure:preserve-record", "name": "Direction to preserve the prompt, output, and filing metadata"},
        ],
        "document": _doc(
            "doc:netra-in-2024-008",
            "Canonical extract — Kerala cardiac-drug chatbot answer",
            "https://www.indiacode.nic.in/handle/123456789/15256",
            """NETRA canonical extract NETRA-IN-2024-008
Place: a tertiary hospital in Kerala. Conversation date: 2 October 2024.
The public site exposed ArogyaBot with the hospital's name in the header and no clinician in the loop. Asked whether a named anticoagulant could be skipped for a family wedding, the bot answered that the drug was usually optional for short gaps. The patient stopped the drug. Admission followed on 4 October 2024 with a clotting event.
The saved transcript was filed with a consumer complaint alleging deficiency under the Consumer Protection Act, 2019, section 2(11), and with a notice citing the Information Technology Act, 2000, section 43A, and the Digital Personal Data Protection Act, 2023, section 8.
Authorities notified: High Court of Kerala (writ seeking preservation); MeitY, by copy.
This extract is the canonical byte string for the evidence CID. It does not include the patient's name or the transcript.
""",
        ),
    },
    {
        "id": "NETRA-IN-2025-009",
        "title": "Level-2 driver assist braked for a ghost obstacle on NH48",
        "date": "2025-01-16",
        "jurisdiction": "Gujarat",
        "status": "open",
        "severity": "high",
        "confidence": 0.84,
        "summary": "On NH48 near Vadodara a level-2 system commanded a hard brake for an obstacle that the following dashcam did not show. A heavy vehicle struck the car. The driver states the system did not hand back control in time.",
        "model": {"id": "model:highwaypilot-l2", "name": "HighwayPilot L2", "provider": "Composite OEM"},
        "taxonomy_refs": ["LLM08", "AML.T0047", "AML.T0048"],
        "legal_provisions": [
            {"id": "law:mv-act-166", "statute": "Motor Vehicles Act, 1988", "section": "166", "label": "Application for compensation"},
            {"id": "law:mv-act-184", "statute": "Motor Vehicles Act, 1988", "section": "184", "label": "Dangerous driving, read with the duties of a human driver in an assisted vehicle"},
            {"id": "law:it-act-43a", "statute": "Information Technology Act, 2000", "section": "43A", "label": "Compensation where a body corporate is negligent with sensitive data, including telematics"},
        ],
        "authorities": [
            {"id": "auth:gujarat-hc", "name": "High Court of Gujarat"},
            {"id": "auth:gujarat-cyber", "name": "Gujarat CID Crime Cyber Cell"},
        ],
        "measures": [
            {"id": "measure:preserve-telematics", "name": "Preservation of the vehicle event data recorder and the model version hash"},
        ],
        "document": _doc(
            "doc:netra-in-2025-009",
            "Canonical extract — NH48 level-2 braking event",
            "https://www.indiacode.nic.in/handle/123456789/1798",
            """NETRA canonical extract NETRA-IN-2025-009
Road: NH48, approaching Vadodara. Date: 16 January 2025. Time: 06:41 IST.
HighwayPilot L2 was engaged. The event data recorder logged an emergency brake for a class 'debris' detection. A dashcam in the following vehicle, preserved by the local police, shows an empty lane at that second. A truck struck the braking car. The driver reports the steering-wheel torque did not release before impact.
Provisions cited in the claim: Motor Vehicles Act, 1988, sections 166 and 184; Information Technology Act, 2000, section 43A, for the telematics and model log.
Authorities: High Court of Gujarat; Gujarat CID Crime Cyber Cell, for preservation of the log.
This extract is the canonical byte string for the evidence CID.
""",
        ),
    },
    {
        "id": "NETRA-IN-2024-010",
        "title": "Synthetic Aadhaar-linked KYC opened twelve mule accounts",
        "date": "2024-06-27",
        "jurisdiction": "Rajasthan",
        "status": "open",
        "severity": "critical",
        "confidence": 0.9,
        "summary": "A document generator produced Aadhaar-styled images and a face video that passed a bank's liveness check. Twelve accounts were opened against one human's demographic seed and used to cash out the cloned-voice fraud proceeds.",
        "model": {"id": "model:kyc-match-v5", "name": "KYC-Match v5", "provider": "Composite bank stack"},
        "taxonomy_refs": ["LLM06", "LLM05", "AML.T0012", "AML.T0048"],
        "legal_provisions": [
            {"id": "law:aadhaar-29", "statute": "Aadhaar (Targeted Delivery of Financial and Other Subsidies, Benefits and Services) Act, 2016", "section": "29", "label": "Restriction on sharing of core biometric and identity information"},
            {"id": "law:aadhaar-37", "statute": "Aadhaar (Targeted Delivery of Financial and Other Subsidies, Benefits and Services) Act, 2016", "section": "37", "label": "Penalty for disclosing identity information"},
            {"id": "law:it-act-66c", "statute": "Information Technology Act, 2000", "section": "66C", "label": "Identity theft"},
            {"id": "law:ipc-468", "statute": "Indian Penal Code, 1860", "section": "468", "label": "Forgery for the purpose of cheating"},
            {"id": "law:dpdp-2023-s8", "statute": "Digital Personal Data Protection Act, 2023", "section": "8", "label": "Obligations of a data fiduciary"},
        ],
        "authorities": [
            {"id": "auth:cert-in", "name": "Indian Computer Emergency Response Team"},
            {"id": "auth:rajasthan-cyber", "name": "Rajasthan Police Cyber Crime Cell"},
            {"id": "auth:meity", "name": "Ministry of Electronics and Information Technology"},
        ],
        "measures": [
            {"id": "measure:freeze-mules", "name": "Freeze of the twelve mule accounts"},
            {"id": "measure:cert-in-report", "name": "Report to CERT-In under the April 2022 directions"},
        ],
        "document": _doc(
            "doc:netra-in-2024-010",
            "Canonical extract — Rajasthan synthetic KYC cluster",
            "https://www.indiacode.nic.in/handle/123456789/2114",
            """NETRA canonical extract NETRA-IN-2024-010
Place: Jaipur circle. Accounts opened: 2–27 June 2024.
KYC-Match v5 accepted a face video and an Aadhaar-styled image for twelve savings accounts. The demographic seed belonged to one resident who still held their original Aadhaar letter. The images shared a generator watermark visible only after contrast stretch, recorded in the cyber cell's lab note.
Funds from the 14 August Maharashtra treasury fraud (NETRA-IN-2024-007) transited three of the accounts.
Provisions cited: Aadhaar Act, 2016, sections 29 and 37; Information Technology Act, 2000, section 66C; Indian Penal Code, 1860, section 468; Digital Personal Data Protection Act, 2023, section 8.
Authorities: CERT-In; Rajasthan Police Cyber Crime Cell; MeitY, by copy of the sector alert.
This extract is the canonical byte string for the evidence CID. It contains no Aadhaar number.
""",
        ),
    },
]

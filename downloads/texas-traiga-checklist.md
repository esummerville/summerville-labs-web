# Texas TRAIGA readiness checklist

See where the text of Texas's AI law, TRAIGA, may touch your business's use of AI, where it is unclear, and keep the documentation that helps if the Attorney General ever asks.

**General information, not legal advice. For decisions about your obligations, talk to a Texas attorney.**

- Source: [Texas H.B. 149 (2025), enrolled bill text, Texas Legislature Online](https://capitol.texas.gov/tlodocs/89R/billtext/html/HB00149F.htm)
- Last reviewed: December 4, 2026
- Web page: https://summervillelabs.com/frameworks/texas-traiga-checklist
- License: Free to use and adapt under CC BY 4.0. Please keep this credit: Summerville Labs, summervillelabs.com. License deed: https://creativecommons.org/licenses/by/4.0/
- When to use: When your business uses AI tools and operates in Texas or serves Texas residents, and again whenever you add a tool.
- Who is in the room: The owner, the operations lead or practice manager, whoever owns each tool, and a Texas attorney for anything the checklist flags.
- Format: A plain summary of the law, three open questions, and 28 checks in six sections, answered yes or no for each tool.

## How to use this with Claude or another AI assistant

Attach this file, then send the prompt below with the brackets filled in.

> Run the attached Texas TRAIGA readiness checklist against our AI tool inventory: [list each tool, its vendor and plan, who uses it, what data goes in, and what the output is used for]. Our business: [what we do, whether we provide health care services, and whether we work for a Texas government agency]. For each tool, answer each check only where I have given you facts; otherwise mark UNKNOWN. Unknown counts as no. Then give me: the outcome from the decision block with the checks that drive it, the documentation we are missing, and a list of questions to take to a Texas attorney. Do not tell me whether TRAIGA applies to us. This is not legal advice; flag anything that needs an attorney.

## How to use it

1. Read what the text says and where the line is unclear. Unless another code is named, a Sec. number is in the Texas Business and Commerce Code as added or changed by H.B. 149; a bill section is a section of H.B. 149 itself.
2. Start with the inventory. Every other section runs against that list.
3. Answer each check yes or no for each tool. Unknown counts as no.
4. Use the Applies to column: skip a check only when it clearly does not describe you, and write down why.
5. Pick one outcome in the decision block. Take anything marked Attorney to a Texas attorney.
6. Run it again every six months, when you add a tool, and when the law changes.

## What the text says

| Topic | What the text says | Where |
|---|---|---|
| Name and date | The Texas Responsible Artificial Intelligence Governance Act (TRAIGA), H.B. 149. It takes effect January 1, 2026. | Bill sections 1 and 10 |
| What counts as AI | Any machine-based system that infers from its inputs how to generate outputs, including content, decisions, predictions, or recommendations, that can influence physical or virtual environments. | Sec. 551.001(1) |
| Who it applies to | A person who promotes, advertises, or conducts business in Texas; produces a product or service used by Texas residents; or develops or deploys an AI system in Texas. The text sets no threshold by size, revenue, or headcount. | Sec. 551.002 |
| What is prohibited | Developing or deploying an AI system in a manner that intentionally aims to incite or encourage a person to commit physical self-harm, including suicide, to harm another person, or to engage in criminal activity; doing so with the sole intent for the system to infringe, restrict, or otherwise impair an individual's rights under the US Constitution; or with the intent to unlawfully discriminate against a protected class, where a disparate impact is not enough by itself to show intent. Also developing or distributing AI with the sole intent of producing, helping produce, or distributing child pornography (Penal Code Sec. 43.26) or deep fake videos or images that violate Penal Code Sec. 21.165, and intentionally developing or distributing AI that carries on text conversations simulating or describing sexual conduct while impersonating or imitating a child under 18. | Sec. 552.052, 552.055, 552.056, 552.057 |
| Federally insured financial institutions | A federally insured financial institution is considered to comply with the discrimination section if it complies with all federal and state banking laws and regulations. | Sec. 552.056(e) |
| Insurance entities | The discrimination section does not apply to an insurance entity providing insurance services if it is subject to the statutes on unfair discrimination, unfair methods of competition, or unfair or deceptive practices in insurance. Insurance entities are insurers described in Insurance Code Sec. 82.002(a), fraternal benefit societies under Insurance Code Chapter 885, and the developers of AI systems they use. | Sec. 552.056(a)(2), (d) |
| Telling people it is AI | A governmental agency that makes available an AI system intended to interact with consumers must tell each consumer, before or at the time of interaction, that they are interacting with AI, even if that would be obvious. A consumer is a Texas resident acting in an individual or household context, not a commercial or employment one. When AI is used in relation to health care service or treatment, the provider must tell the recipient or their personal representative no later than the date the service or treatment is first provided, or as soon as reasonably possible in an emergency. The disclosure must be clear and conspicuous, in plain language, and free of dark patterns; a hyperlink is allowed. | Sec. 551.001(2), 552.051 |
| Duties the text places on government | Sec. 552.051(b) puts the consumer disclosure duty on a governmental agency, a term the text does not define; see Sec. 552.051(c) under Where the line is unclear. The ban on social scoring, and the limit on developing or deploying AI to uniquely identify a specific person using biometric data or images gathered from the internet or another public source without consent, if the gathering would infringe the person's rights, apply to a governmental entity. That term excludes hospital districts and institutions of higher education. | Sec. 552.001(3), 552.051(b), 552.053, 552.054(b) |
| Biometric identifiers | The bill changes the biometric identifier law (retina or iris scans, fingerprints, voiceprints, records of hand or face geometry). An image on the internet or another public source does not by itself mean a person was informed of or consented to capture or storage of these for a commercial purpose, unless the person made it public. That law does not apply to biometric identifiers used in developing, training, evaluating, or offering AI models or systems, unless a system is used or deployed to uniquely identify a specific person, or to AI used against security incidents, identity theft, fraud, harassment, or other illegal activity. If an identifier captured to train AI is later used for a commercial purpose outside those exceptions, the person holding it becomes subject to that law's rules on possessing and destroying biometric identifiers, and to its penalties. A violation of that law is also a violation of TRAIGA. | Bill section 2 (Sec. 503.001); Sec. 552.054(c) |
| Who enforces it | The Texas Attorney General has exclusive authority to enforce Chapter 552, except that a state agency may sanction a person it licenses, registers, or certifies for a violation of Subchapter B, after the person is found in violation under Sec. 552.105 and the Attorney General recommends more enforcement. Those sanctions may include suspension, probation, or revocation of a license or other authorization, and a penalty of up to $100,000. There is no private right of action. | Sec. 552.101, 552.106 |
| What the Attorney General can ask for | If the Attorney General receives a complaint through its online complaint mechanism alleging a violation, it may issue a civil investigative demand and request from the person reported: a high-level description of the system's purpose, intended use, deployment context, and associated benefits; the type of data used to program or train it; high-level descriptions of the categories of data it takes as inputs and of its outputs; metrics used to evaluate its performance; known limitations; a high-level description of post-deployment monitoring and user safeguards; and other documentation reasonably necessary for the investigation. | Sec. 552.102, 552.103 |
| Notice and cure | Before suing, the Attorney General must give written notice naming the provisions. No action may be brought before the 60th day after the notice, and none if before that day you cure the violation and send a written statement that you cured it, provided supporting documentation, and made any necessary changes to internal policies. Sec. 552.105(a)(1) sets a penalty of $10,000 to $12,000 for breaking that statement. | Sec. 552.104 |
| Penalties | For a violation that is not cured, per violation: $10,000 to $12,000 if the court finds it curable or for breaking a cure statement, $80,000 to $200,000 if the court finds it uncurable, and $2,000 to $40,000 a day for a continued violation. The Attorney General may also seek an injunction and recover attorney's fees and costs. A person is presumed to have used reasonable care, and that presumption can be rebutted. No penalty action for a system that has not been deployed. | Sec. 552.105(a), (b), (c), (f) |
| Defenses | In an action by the Attorney General under Sec. 552.105, a defendant may not be found liable if another person uses an AI system affiliated with it in a prohibited way, or if it discovers a violation through feedback, testing including adversarial or red-team testing, following state agency guidelines, or an internal review process while substantially complying with the most recent version of NIST's AI Risk Management Framework: Generative AI Profile or another nationally or internationally recognized risk management framework for AI systems. | Sec. 552.105(e); NIST: (e)(2)(D) |
| Sandbox | The Department of Information Resources must create a program where a participant approved by the department and each applicable agency can test and deploy an AI system for up to 36 months, extendable for good cause, without a license, registration, or other regulatory authorization. Participants report to the department every quarter. The duties and prohibitions in Subchapter B of Chapter 552 cannot be waived. | Sec. 553.051 to 553.053, 553.102 |
| Local rules | Chapter 552 supersedes and preempts any ordinance, resolution, rule, or other regulation adopted by a political subdivision regarding the use of AI systems. | Sec. 552.003 |

## Where the line is unclear

| Question | Why it is unclear |
|---|---|
| Do we deploy AI if we only use a vendor's tool? | The text defines a deployer as a person who deploys an AI system for use in Texas, but it does not define deploy. |
| Does the health care disclosure reach us? | The duty falls on the provider of the service or treatment, and health care services are those provided by an individual licensed, registered, or certified to provide them. The text does not say whether that provider is the licensed individual or the practice that offers the service, or what the disclosure must say beyond the consumer disclosure it borrows from subsection (b). |
| Must a private business tell consumers they are dealing with AI? | Sec. 552.051(c) says a person is required to make the disclosure under subsection (b), while subsection (b) names a government agency. |

## The checks

Gate: Attorney means a no or unknown goes to a Texas attorney; Fix means fix it before relying on the tool; Record means keep the evidence current.

### Inventory

List every tool before you judge any of them.

| ID | Check | Evidence | Owner | Gate | Applies to | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| IN1 | Every AI tool and AI feature in use is listed, including AI built into software you already pay for | A list with the tool, the vendor, the plan, and the feature | Operations lead | Record | Every business | | |
| IN2 | Each tool has a named owner and a list of who uses it | Owner and users on each row | Operations lead | Fix | Every business | | |
| IN3 | The data that goes into each tool is written down: client, employee, payment, health, or none | Data types on each row | Tool owner | Fix | Every business | | |
| IN4 | What each tool's output is used for is written down: a draft a person checks, a decision about a person, or something sent to a customer | Use on each row | Tool owner | Fix | Every business | | |
| IN5 | Tools you built, trained, or configured yourself are marked apart from tools used as sold | A flag on each row | Tool owner | Record | If you build AI | | |

### Prohibited-use screen

The prohibitions in Sec. 552.052, 552.055, 552.056, and 552.057 turn on intent. They reach a person who develops or deploys a system (develops or distributes, for Sec. 552.057); whether only using a vendor's tool counts is unclear, so answer for every tool. A no, or a tool you cannot answer for, goes to an attorney.

| ID | Check | Evidence | Owner | Gate | Applies to | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| PU1 | No tool is developed or deployed in a manner that intentionally aims to incite or encourage physical self-harm, including suicide, harm to another person, or criminal activity | A yes or no per tool, signed by its owner | Owner | Attorney | Every business | | |
| PU2 | No tool is developed or deployed with the sole intent that it infringe, restrict, or otherwise impair anyone's rights under the US Constitution | A yes or no per tool, signed by its owner | Owner | Attorney | Every business | | |
| PU3 | No tool is developed or deployed with the intent to unlawfully discriminate against a protected class | A yes or no per tool; for any tool that screens, prices, or approves people, the criteria it uses | Owner | Attorney | Every business | | |
| PU4 | No tool is developed or distributed with the sole intent of producing, helping produce, or distributing child pornography or deep fakes that violate the Penal Code, and none is intentionally developed or distributed to carry on sexual text conversations while imitating a child | A yes or no per tool, signed by its owner | Owner | Attorney | Every business | | |
| PU5 | Any tool that captures or matches a retina or iris scan, fingerprint, voiceprint, or record of hand or face geometry is listed with how consent is obtained | The tool, the identifier, and the consent wording | Owner | Attorney | Biometrics | | |

### Disclosures

Write down whether any disclosure duty applies to you and why. If you cannot tell, that is a question for an attorney.

| ID | Check | Evidence | Owner | Gate | Applies to | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| DS1 | For each tool that talks with the public, you have written down whether any disclosure duty applies to you, and why | A note per tool, with open questions marked | Owner | Attorney | Every business | | |
| DS2 | If AI is used in relation to a health care service or treatment you provide, patients or their representatives are told no later than the date the service or treatment is first provided, or as soon as reasonably possible in an emergency | The wording and where it appears: intake form, portal, or consent | Practice manager | Attorney | Health care | | |
| DS3 | Each required disclosure is clear and conspicuous, in plain language, and free of dark patterns; a link to it is allowed | A screenshot of the disclosure as patients see it | Practice manager | Fix | Health care | | |
| DS4 | If you build or run AI for a Texas state or local government body, you have written down which duties the text places on it: consumer disclosure on a governmental agency, a term the text does not define; no social scoring and limits on biometric identification on a governmental entity, which excludes hospital districts and institutions of higher education | A note in the contract file | Owner | Record | Government work | | |

### Documentation for a defense

TRAIGA does not require a private business to keep these records; the one reporting duty is a quarterly report for participants in the state's AI sandbox program (Sec. 553.102). The records help because, after a complaint, the Attorney General may ask for this kind of description (Sec. 552.103); to bar a suit after a notice, your written statement must say you provided supporting documentation showing how you cured the violation (Sec. 552.104); and the defenses in Sec. 552.105(e) include discovering a violation through feedback, testing, or an internal review process while substantially complying with the most recent version of NIST's Generative AI Profile or another nationally or internationally recognized risk management framework for AI systems. That profile applies the NIST AI Risk Management Framework's functions: Govern, Map, Measure, and Manage. These checks borrow the four function names; completing them is not the same as substantially complying with the profile. Ask your attorney what that defense would need.

| ID | Check | Evidence | Owner | Gate | Applies to | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| DD1 | Govern: someone owns AI use, a written AI use policy exists, and it names who approves new tools | The policy and the owner's name (see the AI use policy template) | Owner | Fix | Every business | | |
| DD2 | Map: each tool's purpose, users, data in, and outputs are written down | The inventory, checks IN1 to IN4 | Operations lead | Record | Every business | | |
| DD3 | Measure: each tool's output is checked on a schedule, and known limitations are written down | Dated review notes or test results | Tool owner | Fix | Every business | | |
| DD4 | Manage: staff, clients, and vendors have a way to report a problem, and each report has a dated record of what was done | The report log | Owner | Fix | Every business | | |
| DD5 | Tools you built are tested on purpose before and after launch, including attempts to make them misbehave | Dated test notes | Tool owner | Fix | If you build AI | | |
| DD6 | The internal review is dated and repeated every six months | The last two review dates and what changed | Owner | Record | Every business | | |

### Vendors

Some of what the Attorney General may ask about a system, such as the type of data used to train it and its known limitations, sits with the vendor. Ask each vendor for it in writing now.

| ID | Check | Evidence | Owner | Gate | Applies to | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| VN1 | For each vendor, you know what the contract says about using your data to train its models | The clause, or a note that there is none | Operations lead | Fix | Every business | | |
| VN2 | For each vendor, you know how it tests the tool and what limitations it documents | Vendor documentation or a written answer | Tool owner | Record | Every business | | |
| VN3 | The vendor's terms say which uses are not allowed, and your use fits them | The acceptable use terms, read and noted | Tool owner | Fix | Every business | | |
| VN4 | You know how the vendor reports a problem or misuse to you, and who receives that report | The contact path, written down | Operations lead | Record | Every business | | |

### If a notice arrives

The Attorney General must give written notice before suing, and may not sue before the 60th day after it (Sec. 552.104). Plan the response before you need it.

| ID | Check | Evidence | Owner | Gate | Applies to | Status | Evidence link |
|---|---|---|---|---|---|---|---|
| NA1 | One person owns the response to a notice or civil investigative demand from the Attorney General, with a named backup | Names, written down | Owner | Fix | Every business | | |
| NA2 | The response plan starts with a call to a Texas attorney | The attorney's name and number | Owner | Fix | Every business | | |
| NA3 | The plan lists what must be done before the 60th day after the notice date: the cure, the supporting documentation, any necessary policy change, and the written statement | A dated timeline template | Owner | Fix | Every business | | |
| NA4 | You can pull the inventory, screen answers, disclosures, and review records within a week | A dated test pull | Operations lead | Record | Every business | | |

## What to do next

- **No action beyond records:** every Attorney and Fix check is a yes for every tool. Keep the inventory and evidence current, and run the checklist again in six months or when you add a tool.
- **Fix before relying on it:** every Attorney check is a yes, but a Fix check is a no or unknown. Fix it before that tool's output reaches a client, a patient, or money.
- **Talk to an attorney now:** any Attorney check is a no or unknown, you cannot tell whether a duty applies to you, or a notice or civil investigative demand from the Attorney General has arrived.

Unknown counts as no.

This checklist does not decide whether TRAIGA applies to you. It shows where the text touches your use of AI and where the line is unclear.

## Questions people ask

### Does TRAIGA apply to my small business?

The AI subtitle the Act adds applies only to a person who promotes, advertises, or conducts business in Texas, produces a product or service used by Texas residents, or develops or deploys an AI system in Texas (Sec. 551.002). It sets no threshold by size, revenue, or headcount. Most of the prohibitions are written for a person who develops or deploys a system, and the text does not define deploy, so whether using a vendor's tool brings you within them is unclear. A Texas attorney can tell you where your business stands.

### What does TRAIGA require of a small business that only uses AI tools?

Apart from a quarterly report for participants in the state's AI sandbox program (Sec. 553.102), the text sets no duty for a private business to keep records or adopt a policy. It prohibits developing or deploying AI with certain intents, such as encouraging self-harm or crime or unlawfully discriminating against a protected class, and because the text does not define deploy, whether only using a vendor's tool counts is unclear. It also changes the biometric identifier law, a violation of which is now also a TRAIGA violation; requires the provider of a health care service or treatment that uses AI to tell the patient or their representative no later than the date it is first provided, or as soon as reasonably possible in an emergency; and leaves unclear whether a private business must tell consumers they are dealing with AI, since Sec. 552.051(b) names a governmental agency while (c) says a person is required to make that disclosure. Records still help: after a complaint through the Attorney General's online mechanism, a civil investigative demand may ask for high-level descriptions of your systems, and a cure statement must say you provided supporting documentation.

### Who enforces TRAIGA, and what happens if we get a notice?

The Texas Attorney General has exclusive authority to enforce it, except that a state agency may sanction a person it licenses, registers, or certifies for a violation of Subchapter B, with a penalty of up to $100,000, once the person is found in violation under Sec. 552.105 and the Attorney General recommends it; there is no private right of action. Before suing, the Attorney General must send written notice naming the provisions and may not sue before the 60th day after it. If before that day you cure the violation and send a written statement that you cured it, provided supporting documentation showing how, and made any necessary changes to internal policies to reasonably prevent further violation, no action may be brought for it, though breaking that statement carries its own penalty. Call a Texas attorney the day a notice arrives.

### Does following the NIST AI Risk Management Framework help?

It can. The text says a defendant may not be found liable if it discovers a violation through an internal review process while substantially complying with the most recent version of NIST's AI Risk Management Framework: Generative AI Profile or another nationally or internationally recognized risk management framework for AI systems (Sec. 552.105(e)(2)(D)). It names the Generative AI Profile, which applies the framework's functions Govern, Map, Measure, and Manage to generative AI. Mapping what you already do to those four functions is a practical place to start.

## Where this comes from

Built from the compliance programs I have delivered under PCI DSS, SOC 2, SOX, and ITAR, applied to Texas's 2026 AI law.

## Further reading

Public references for background, not endorsements.

- [Texas H.B. 149 (2025), enrolled bill text](https://capitol.texas.gov/tlodocs/89R/billtext/html/HB00149F.htm)
- [Texas H.B. 149 (2025), bill history](https://capitol.texas.gov/BillLookup/History.aspx?LegSess=89R&Bill=HB149)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [NIST AI 600-1, Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile](https://doi.org/10.6028/NIST.AI.600-1)

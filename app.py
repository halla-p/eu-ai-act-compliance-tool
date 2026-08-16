import streamlit as st
from logic.rules import Role, SystemCharacteristics, ComplianceContext, run_pipeline
from utils.pdf import generate_pdf_report

# --- CALLBACKS FOR MUTUALLY EXCLUSIVE "NONE OF THE ABOVE" ---
def on_prohibited_none_change():
    if st.session_state.get("prohibited_none"):
        for i in range(1, 9):
            st.session_state[f"prohibited_{i}"] = False

def on_prohibited_item_change():
    if any(st.session_state.get(f"prohibited_{i}") for i in range(1, 9)):
        st.session_state["prohibited_none"] = False

st.set_page_config(page_title="EU AI Act Compliance Tool", layout="centered")
st.title("🇪🇺⚖️ EU AI Act Compliance Tool")
st.markdown(
    """
    **Determine your legal obligations, risk classification, and governance requirements under [Regulation (EU) 2024/1689](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02024R1689-20260727).**

    This diagnostic evaluates AI architectures against EU statutory criteria:
    * **Article 2 & 3** (Scope & Value-Chain Roles)
    * **Article 5** (Prohibited AI Practices)
    * **Article 6 & Annexes I/III** (High-Risk Classification & Art. 6(3) Derogations)
    * **Article 25** (Value Chain Responsibilities & Role Transformation)
    * **Article 27** (Fundamental Rights Impact Assessment)
    * **Chapter IV & V (Arts. 50–56)** (Specific Transparency & GPAI Governance)
    """
)
st.caption("⏱️ **Estimated time:** 3–5 minutes | 📄 **Output:** Downloadable PDF Assessment Report")
st.divider()

# --- ENTITY SELECTOR ---
st.header("1. Entity Role")


st.markdown("#### What is your organisation's primary legal role?")
role_str = st.radio("Select your primary legal role:", [r.value for r in Role], horizontal=True)
is_provider = (role_str == Role.PROVIDER.value)

with st.expander("❓ Unsure about your legal role under Article 3? Click for definitions"):
    st.markdown(
        """
        | Legal Role | Statutory Definition (Article 3) | Common Example |
        | :--- | :--- | :--- |
        | **Provider** | a natural or legal person, public authority, agency or other body that develops an AI system or a general-purpose AI model or that has an AI system or a general-purpose AI model developed and places it on the market or puts the AI system into service under its own name or trademark, whether for payment or free of charge | Software vendor selling an AI recruiting platform. |
        | **Deployer** | a natural or legal person, public authority, agency or other body using an AI system under its authority except where the AI system is used in the course of a personal non-professional activity | An enterprise or university using an AI tool to evaluate job applicants. |
        | **Importer** | a natural or legal person located or established in the Union that places on the market an AI system that bears the name or trademark of a natural or legal person established in a third country | EU subsidiary distributing US-developed AI medical software in Europe. |
        | **Distributor** | a natural or legal person in the supply chain, other than the provider or the importer, that makes an AI system available on the Union market | Reseller or app store listing an AI product without modifying it. |
        """
    )

# --- HANDOVER (ART. 25) ---
triggers_handover = False
if not is_provider:
    st.info(f"💡 **Article 25 Check:** Since you selected **{role_str}**, indicate if your activities trigger a legal role transformation:")
    triggers_handover = st.checkbox("I put my name/trademark on an existing system, substantially modify it, or change its intended purpose to high-risk.", help=(
        "Article 25(1): Any distributor, importer, deployer, or other third-party who puts their name or trademark on a high-risk AI system, "
        "makes a substantial modification to it, or modifies the intended purpose of an AI system in such a way that it becomes a high-risk AI system turns into a legal Provider."
    ))

# --- HIGH-RISK ASSESSMENT ---
st.header("2. High-Risk Assessment")

# --- ANNEX I SECTION B ---
st.markdown("#### Annex I Section B: Regulated Transport & Mobility")
st.caption("AI safety components in these sectors automatically trigger Article 6(1) High-Risk status:")

b_1 = st.checkbox("Civil aviation security / safety (Reg 300/2008 & Reg 2018/1139)")
b_2 = st.checkbox("Motor vehicles, trailers & systems (Reg 2018/858 / Reg 2019/2144)")
b_3 = st.checkbox("Two/three-wheel vehicles & quadricycles (Reg 168/2013)")
b_4 = st.checkbox("Agricultural and forestry vehicles (Reg 167/2013)")
b_5 = st.checkbox("Marine equipment (Dir 2014/90/EU)")
b_6 = st.checkbox("Interoperability of the rail system (Dir 2016/797)")

is_annex_i_b = any([b_1, b_2, b_3, b_4, b_5, b_6])

# --- ANNEX I SECTION A, conditional on Section B answer ---
is_annex_i_a = False
req_third_party = False

if not is_annex_i_b:
    st.divider()
    st.markdown("#### Annex I Section A: Product Safety Directives")
    st.caption("Select if the AI is a safety component in any of the following regulated products:")

    col1, col2 = st.columns(2)

    with col1:
        a_1 = st.checkbox("Machinery (Dir 2006/42/EC)")
        a_2 = st.checkbox("Toys (Dir 2009/48/EC)")
        a_3 = st.checkbox("Recreational & personal watercraft (Dir 2013/53/EU)")
        a_4 = st.checkbox("Lifts & safety components (Dir 2014/33/EU)")
        a_5 = st.checkbox("Explosive atmospheres / ATEX (Dir 2014/34/EU)")
        a_6 = st.checkbox("Radio equipment (Dir 2014/53/EU)")

    with col2:
        a_7 = st.checkbox("Pressure equipment (Dir 2014/68/EU)")
        a_8 = st.checkbox("Cableway installations (Reg 2016/424)")
        a_9 = st.checkbox("Personal protective equipment / PPE (Reg 2016/425)")
        a_10 = st.checkbox("Appliances burning gaseous fuels (Reg 2016/426)")
        a_11 = st.checkbox("Medical devices (Reg 2017/745 / MDR)")
        a_12 = st.checkbox("In vitro diagnostic devices (Reg 2017/746 / IVDR)")

    is_annex_i_a = any([
        a_1, a_2, a_3, a_4, a_5, a_6,
        a_7, a_8, a_9, a_10, a_11, a_12
    ])

    if is_annex_i_a:
        req_third_party = st.radio(
            "Is the product required to undergo a 3rd-party conformity assessment under that sectoral law?",
            ["Yes", "No"],
            index=1,
            help="E.g., Class IIa/IIb/III medical devices or Annex IV machinery require a Notified Body; self-certified Class I devices do not."
        ) == "Yes"

# --- ANNEX III: Standalone Critical Use Cases (Always Visible) ---
st.divider()
st.markdown("#### Annex III: Standalone High-Risk Use Cases")
st.caption("Evaluated independently under Article 6(2):")

iii_1 = st.checkbox("Biometrics (Remote identification, categorization, emotion recognition)")
iii_2 = st.checkbox("Critical infrastructure (Safety components in digital, energy, water, transport)")
iii_3 = st.checkbox("Education and vocational training (Admissions, scoring, monitoring)")
iii_4 = st.checkbox("Employment, worker management & self-employment (Recruitment, task allocation, evaluation)")
iii_5 = st.checkbox("Access to essential private & public services (Credit scoring, insurance risk pricing, triage)")
iii_6 = st.checkbox("Law enforcement (Polygraphs, evidence assessment, profiling)")
iii_7 = st.checkbox("Migration, asylum, and border control (Application examination, risk assessment)")
iii_8 = st.checkbox("Administration of justice and democratic processes")

is_annex_iii = any([iii_1, iii_2, iii_3, iii_4, iii_5, iii_6, iii_7, iii_8])

poses_sig_risk = True
is_profiling = False
if is_annex_iii:
    poses_sig_risk = st.radio(
        "Does the system pose a significant risk of harm to health, safety, or fundamental rights?",
        ["Yes", "No"],
        index=0,
        help="Article 6(3): Narrow procedural tasks or outputs improving human activity may derogate from High-Risk status."
    ) == "Yes"

    is_profiling = st.checkbox(
        "Does the AI system perform profiling of natural persons (Art. 4(4) GDPR)?",
        help="Article 6(3) last subpara: Profiling systems are ALWAYS High-Risk."
    )

# Calculating High-Risk status
temp_hr = is_annex_i_b or (is_annex_i_a and req_third_party) or (is_annex_iii and (poses_sig_risk or is_profiling))

# --- HANDOVER NOTIFICATION BANNER ---
if not is_provider and triggers_handover and temp_hr:
    st.divider()
    st.warning(
        f"⚠️ **ARTICLE 25(1) ROLE TRANSFORMATION DETECTED**\n\n"
        f"Because you indicated rebranding, substantial modification, or intended purpose shift of a high-risk system, "
        f"your legal role transforms from **{role_str}** to **PROVIDER**.\n\n"
        f"Further assessment sections will reflect your new role."
    )

# Role Flag: Handover immediately treats the user as Provider across downstream UI
effective_is_provider_ui = is_provider or (triggers_handover and temp_hr)

# --- TERRITORIAL SCOPE ---
st.divider()
st.header("3. Territorial Scope")
st.markdown("#### Does your AI system meet any of the following criteria?")

geo_scope_option = None
is_geo_out_of_scope = False
provider_placing_system = False

if effective_is_provider_ui:
    geo_scope_option = st.radio(
        "Select your territorial nexus to the EU:",
        [
            "I'm placing on the market or putting into service AI systems in the EU",
            "I am placing on the market general purpose AI models in the EU",
            "My AI system's output is used in the EU",
            "None of the above"
        ]
    )
    if geo_scope_option == "I'm placing on the market or putting into service AI systems in the EU":
        provider_placing_system = True
    elif geo_scope_option == "None of the above":
        is_geo_out_of_scope = True

elif role_str == Role.DEPLOYER.value:
    geo_scope_option = st.radio(
        "Select your territorial nexus to the EU:",
        [
            "I'm established or located within the EU",
            "My AI system's output is used in the EU",
            "None of the above"
        ]
    )
    if geo_scope_option == "None of the above":
        is_geo_out_of_scope = True

elif role_str == Role.IMPORTER.value:
    geo_scope_option = st.radio(
        "Select your territorial nexus to the EU:",
        [
            "I am established or located within the EU and I am placing on the market an AI system that bears the name or trademark of somebody established outside of the EU",
            "None of the above"
        ]
    )
    if geo_scope_option == "None of the above":
        is_geo_out_of_scope = True

elif role_str == Role.DISTRIBUTOR.value:
    geo_scope_option = st.radio(
        "Select your territorial nexus to the EU:",
        [
            "I make an AI system available on the EU market",
            "None of the above"
        ]
    )
    if geo_scope_option == "None of the above":
        is_geo_out_of_scope = True

# Set the high-risk exception flag immediately when Annex I Section A lacks a 3rd-party assessment
annex_1_a_exception_flag = is_annex_i_a and not req_third_party

# Hide downstream sections if the system has no territorial nexus to the EU
show_downstream_capabilities = not is_geo_out_of_scope

if is_geo_out_of_scope:
    st.error("⛔ **OUT OF SCOPE:** Based on your response, this entity/system has no territorial nexus to the EU under Article 2(1), and is out of scope of the regulation.")

if annex_1_a_exception_flag:
    st.info(
        "ℹ️ **Article 6(1) High-Risk Exception:** An Annex I product was identified without a 3rd-party "
        "conformity requirement. This system is exempt from High-Risk (Chapter III) classification, "
        "but remains subject to general requirements (e.g., Article 5 prohibitions, Article 50 transparency)."
    )

# --- SYSTEM FEATURES AND EXCLUSIONS ---
is_gpai_high_impact = False
is_mil = False
is_pub_auth = False
is_rd = False
is_os = False
is_pers = False
is_prohibited = False
prov_humans = False
prov_synth = False
dep_deepfake = False
dep_pub_txt = False
dep_biometric = False
is_public_body = False

if show_downstream_capabilities:
    st.divider()
    st.header("4. System Capabilities & Features")

# Only show GPAI classification to Providers (or Article 25 transformed Providers)
    if effective_is_provider_ui:
        st.markdown("#### General Purpose AI (GPAI) Model Classification")
        gpai_option = st.radio(
            "Does your organization provide/place on the market a General Purpose AI (GPAI) model meeting systemic risk criteria?",
            [
                "None of the above",
                "It has high-impact capabilities (e.g., cumulative training compute > 10^25 FLOPs under Art. 51(2))",
                "The Commission has designated it as presenting systemic risk (Annex XIII criteria / Art. 51(1)(b))",
            ],
            index=0,
            help=(
                "Articles 51 & 52: Applies to Providers placing GPAI models on the Union market. "
                "Models exceeding 10^25 FLOPs or designated by the Commission carry systemic risk obligations (Arts. 54–55)."
            )
        )
        is_gpai_high_impact = (gpai_option != "None of the above")
    else:
        is_gpai_high_impact = False

# --- EXCLUSIONS ---

    st.markdown("#### Does your AI system fall within any of the following use cases?")
    is_mil = st.checkbox("Developed and used solely for military/defence use")
    is_pub_auth = st.checkbox("Used by public authorities or international organisations for international cooperation or agreements for law enforcement and judicial cooperation")
    is_rd = st.checkbox("Developed and used solely for research and development activity with no testing in real world conditions")
    is_os = st.checkbox("Provided under free and open-source licence")
    is_pers = st.checkbox("Used purely for personal, non-professional activity")

# --- PROHIBITED PRACTICES ---

    st.markdown("#### Does your AI system perform any of these functions?")

    prohibited_1 = st.checkbox(
        "Deploying subliminal, manipulative, or deceptive techniques to distort behaviour and impair informed decision-making causing significant harm",
        key="prohibited_1",
        on_change=on_prohibited_item_change
    )
    prohibited_2 = st.checkbox(
        "Exploiting vulnerabilities associated with age, disability, or specific socio-economic situations to distort behaviour causing significant harm",
        key="prohibited_2",
        on_change=on_prohibited_item_change
    )
    prohibited_3 = st.checkbox(
        "Biometric categorisation evaluating or inferring sensitive/protected attributes (e.g., race, political opinions, trade union membership, religious beliefs, sexual orientation)",
        key="prohibited_3",
        on_change=on_prohibited_item_change
    )
    prohibited_4 = st.checkbox(
        "Social scoring evaluating trustworthiness leading to detrimental or disproportionate treatment",
        key="prohibited_4",
        on_change=on_prohibited_item_change
    )
    prohibited_5 = st.checkbox(
        "Predictive policing assessing risk of committing criminal offenses based solely on profiling or personality traits",
        key="prohibited_5",
        on_change=on_prohibited_item_change
    )
    prohibited_6 = st.checkbox(
        "Untargeted scraping of facial images from the internet or CCTV footage to expand facial recognition databases",
        key="prohibited_6",
        on_change=on_prohibited_item_change
    )
    prohibited_7 = st.checkbox(
        "Emotion recognition in the workplace or educational institutions (except for medical or safety reasons)",
        key="prohibited_7",
        on_change=on_prohibited_item_change
    )
    prohibited_8 = st.checkbox(
        "'Real-time' remote biometric identification in publicly accessible spaces for law enforcement (outside narrow Article 5(2) exceptions)",
        key="prohibited_8",
        on_change=on_prohibited_item_change
    )
    prohibited_none = st.checkbox(
        "None of the above",
        key="prohibited_none",
        on_change=on_prohibited_none_change
    )

    # Aggregation logic: True if any item is checked and "None of the above" is False
    has_prohibited_items = any([
        prohibited_1, prohibited_2, prohibited_3, prohibited_4,
        prohibited_5, prohibited_6, prohibited_7, prohibited_8
    ])
    is_prohibited = has_prohibited_items and not prohibited_none

    st.divider()
    st.header("5. Specific Transparency Rules")

    if effective_is_provider_ui:
        st.markdown("#### Does your AI:")
        prov_humans = st.checkbox("Interact directly with natural persons?")
        prov_synth = st.checkbox("Generate synthetic audio, image, video, or text content?")
    elif role_str == Role.DEPLOYER.value:
        st.markdown("**Deployer Transparency Duties (Art. 50(3)-(4)):**")
        dep_deepfake = st.checkbox("Generates or manipulates deepfakes?")
        dep_pub_txt = st.checkbox("Generates public interest text published to the public?")
        dep_biometric = st.checkbox("Operates emotion recognition or biometric categorization?")
    else:
        st.info("ℹ️ As an Importer / Distributor without handover activities, direct Article 50 transparency duties do not apply to you.")


# FRIA and Credit edge case
is_public_body = False
is_credit_or_insurance_pricing = False

if temp_hr and is_annex_iii and role_str == Role.DEPLOYER.value and not triggers_handover:
    st.divider()
    st.subheader("Fundamental Rights Impact Assessment (Art. 27)")
    is_public_body = st.checkbox(
        "Are you a body governed by public law or a private entity providing public services?",
        help="Article 27(1)(a): Applies to public entities and private entities delivering public services."
    )
    is_credit_or_insurance_pricing = st.checkbox(
        "Is the system used for creditworthiness evaluation / credit scoring (Annex III 5(b)) or life/health insurance risk assessment and pricing (Annex III 5(c))?",
        help="Article 27(1)(b)–(c): Private operators deploying AI for credit scoring or life/health insurance risk assessment are strictly required to conduct a FRIA."
    )

# --- SUBMIT & RUN PIPELINE ---

# Initialize session state for the assessment context if it doesn't exist
if "ctx" not in st.session_state:
    st.session_state.ctx = None

if st.button("Run Compliance Engine", type="primary"):
    sys_chars = SystemCharacteristics(
        triggers_handover=triggers_handover,
        is_annex_i_b=is_annex_i_b,
        is_annex_i_a=is_annex_i_a,
        requires_third_party_conformity=req_third_party,
        is_annex_iii=is_annex_iii,
        poses_significant_risk=poses_sig_risk,
        is_profiling=is_profiling,
        is_geo_out_of_scope=is_geo_out_of_scope,
        provider_placing_system=provider_placing_system,
        annex_1_a_exception=annex_1_a_exception_flag,
        is_gpai_high_impact=is_gpai_high_impact,
        is_military_only=is_mil,
        is_public_authority_intl_coop=is_pub_auth,
        is_pure_lab_rd=is_rd,
        is_open_source_exempt=is_os,
        is_purely_personal=is_pers,
        is_prohibited_practice=is_prohibited,
        provider_interacts_humans=prov_humans,
        provider_generates_synthetic=prov_synth,
        deployer_deepfakes=dep_deepfake,
        deployer_public_interest_text=dep_pub_txt,
        deployer_emotion_biometric=dep_biometric,
        is_public_body_or_service=is_public_body,
        is_credit_or_insurance_pricing=is_credit_or_insurance_pricing
    )

    ctx = ComplianceContext(role=Role(role_str), system=sys_chars)
    # Save the evaluated pipeline output in session state so it survives reruns
    st.session_state.ctx = run_pipeline(ctx)

# --- DISPLAY RESULTS ---
def get_severity_rank(ob) -> int:
    art = ob.article

    # 1. Prohibited Practice (Article 5 only, exclude Art 50/51/53/55)
    if art == "Article 5" or art.startswith("Article 5("):
        return 1
    # 2. High-Risk / Handover (Article 6 High Risk, Article 25)
    if (art == "Article 6" or art.startswith("Article 6(")) and "6(3)" not in art and "6(1)" not in art:
        return 2
    if "Article 25" in art:
        return 2
    # 3. FRIA (Article 27)
    if "Article 27" in art:
        return 3
    # 4. General Purpose AI (Articles 51, 53, 55)
    if any(a in art for a in ["Article 51", "Article 52", "Article 53", "Article 54", "Article 55"]):
        return 4
    # 5. Specific Transparency (Article 50)
    if "Article 50" in art:
        return 5
    # 6. Informational Derogations & Notices (Art 6(1), Art 6(3))
    if "Article 6(3)" in art or "Article 6(1)" in art:
        return 6
    # 7. AI Literacy (Article 4)
    if "Article 4" in art:
        return 7
    return 99

def get_obligation_badge(ob) -> str:
    # Returns emoji badge based on severity rank.
    rank = get_severity_rank(ob)
    badge_map = {
        1: "🚨",  # Prohibited / Critical
        2: "⚠️",  # High Risk / Handover
        3: "📜",  # FRIA
        4: "⚡",  # GPAI Systemic
        5: "🔵",  # Limited Risk / Transparency
        6: "ℹ️",  # NCA Notice
        7: "📖",  # AI Literacy
    }
    return badge_map.get(rank, "📌")

if st.session_state.ctx is not None:
    ctx = st.session_state.ctx

    st.divider()
    st.header("📊 Compliance Assessment Results")

# --- SCOPE AND ROLE STATUS BANNER ---

    if not ctx.is_in_scope:
        st.error(f"### ⛔ OUT OF SCOPE\n\n**Reason:** {ctx.scope_reason}")
    else:
        if ctx.role != ctx.initial_role:
            st.success(
                f"### ✅ IN SCOPE — Assessed Legal Role: **{ctx.role.value}**"
            )
        else:
            st.success(f"### ✅ IN SCOPE — Assessed Legal Role: **{ctx.role.value}**")

        # Warnings (e.g. Handover notes)
        for w in ctx.warnings:
            st.info(f"ℹ️ {w}")

        st.markdown("<br>", unsafe_allow_html=True)

# --- RISK TIER CARDS ---
        st.subheader("Assessed Risk Classification(s)")

        # --- A. UNACCEPTABLE RISK (Exclusive Override) ---
        if "UNACCEPTABLE_RISK" in ctx.risk_tiers:
            st.error(
                "### 🚨 UNACCEPTABLE RISK (Article 5 Prohibited Practice)\n\n"
                "**Status:** BANNED FROM THE EU MARKET\n\n"
                "This AI system involves prohibited practices under Article 5 (e.g., subliminal manipulation, "
                "exploiting vulnerabilities, untargeted facial scraping, or prohibited biometrics). "
                "It cannot be placed on the market, put into service, or used in the European Union."
            )
        else:
            # --- B. HIGH RISK (Annex I & III Systems) ---
            if "HIGH_RISK" in ctx.risk_tiers:
                st.warning(
                    "### ⚠️ HIGH RISK — Chapter III Compliance Framework Triggered\n\n"
                    "Before placing this system on the EU market or putting it into service, "
                    "you must satisfy the mandatory Chapter III requirements:\n\n"
                    "* **Risk Management System** (Article 9)\n"
                    "* **Data Governance & Management** (Article 10)\n"
                    "* **Technical Documentation** (Article 11 & Annex IV)\n"
                    "* **Automatic Record-Keeping / Logging** (Article 12)\n"
                    "* **Transparency & Provision of Instructions for Use to Deployers** (Article 13)\n"
                    "* **Human Oversight Architecture** (Article 14)\n"
                    "* **Accuracy, Robustness & Cybersecurity** (Article 15)\n"
                    "* **Quality Management System & Conformity Assessment** (Articles 17 & 43)"
                )
            # --- C. SYSTEMIC RISK (GPAI Models) ---
            if "SYSTEMIC_RISK" in ctx.risk_tiers:
                with st.container(border=True):
                    st.markdown("#### ⚡ SYSTEMIC RISK — General Purpose AI (Articles 51–55)")
                    st.markdown(
                        "This General Purpose AI model possesses **high-impact capabilities** or has been "
                        "designated by the European Commission as presenting systemic risk.\n\n"
                        "**Key Requirements:** Model evaluation, adversarial testing (red-teaming), "
                        "cybersecurity tracking, and incident reporting to the AI Office."
                    )
            # --- D. LIMITED RISK (Transparency Duties) ---
            if "LIMITED_RISK" in ctx.risk_tiers:
                st.info(
                    "### ℹ️ LIMITED RISK — Specific Transparency Duties (Article 50)\n\n"
                    "This system triggers specific transparency duties designed to inform users and prevent deception. "
                    "You must ensure clear disclosures regarding AI interaction, synthetic content marking, or deepfakes."
                )

            # --- E. MINIMAL / NO RISK (Default Fallback) ---
            if "MINIMAL_RISK" in ctx.risk_tiers or not ctx.risk_tiers:
                st.success(
                    "### ✅ MINIMAL / NO STATUTORY RISK\n\n"
                    "This system does not trigger mandatory high-risk or prohibited classifications under Articles 5, 6, or 50.\n\n"
                    "**Next Steps:** Adhere to baseline AI Literacy duties (Article 4) and consider adopting "
                    "voluntary Codes of Conduct (Article 95)."
                )

        st.markdown("<br>", unsafe_allow_html=True)

# --- MANDATORY OBLIGATIONS ---
        st.subheader("📋 Applicable Mandatory Obligations")

        if ctx.obligations:
            # Sort obligations strictly by severity rank (Prohibited -> High-Risk -> GPAI -> Transparency -> Literacy)
            sorted_obligations = sorted(ctx.obligations, key=get_severity_rank)

            for ob in sorted_obligations:
                badge_icon = get_obligation_badge(ob)
                with st.expander(f"{badge_icon} **[{ob.article}] {ob.title}**"):
                    st.write(ob.description)
        else:
            st.write("No mandatory obligations generated.")

# --- PDF DOWNLOAD ---
        st.divider()
        pdf_data = generate_pdf_report(ctx)
        st.download_button(
            label="📄 Download Full Assessment PDF Report",
            data=pdf_data,
            file_name="EU_AI_Act_Compliance_Report.pdf",
            mime="application/pdf",
            use_container_width=True
        )

# --- FOOTER & DISCLAIMER ---
st.divider()
st.caption(
    """
    ⚠️ **Legal Disclaimer:** This tool provides automated screening based on the text of Regulation (EU) 2024/1689 (EU AI Act).
    It is provided for informational and preliminary assessment purposes only and does not constitute formal legal counsel.
    Organizations should consult qualified legal professionals regarding specific regulatory compliance strategies.\n\n
    Not affiliated with EU institutions.
    """
)

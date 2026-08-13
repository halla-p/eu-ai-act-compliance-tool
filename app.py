import streamlit as st
from logic.rules import Role, SystemCharacteristics, ComplianceContext, run_pipeline
from utils.pdf import generate_pdf_report

# --- CALLBACKS FOR MUTUALLY EXCLUSIVE "NONE OF THE ABOVE" ---
def on_b_none_change():
    if st.session_state.get("b_none"):
        for i in range(1, 8):
            st.session_state[f"b_{i}"] = False

def on_b_item_change():
    if any(st.session_state.get(f"b_{i}") for i in range(1, 8)):
        st.session_state["b_none"] = False

def on_a_none_change():
    if st.session_state.get("a_none"):
        for i in range(1, 13):
            st.session_state[f"a_{i}"] = False

def on_a_item_change():
    if any(st.session_state.get(f"a_{i}") for i in range(1, 12)):
        st.session_state["a_none"] = False

def on_iii_none_change():
    if st.session_state.get("iii_none"):
        for i in range(1, 9):
            st.session_state[f"iii_{i}"] = False

def on_iii_item_change():
    if any(st.session_state.get(f"iii_{i}") for i in range(1, 9)):
        st.session_state["iii_none"] = False

def on_prohibited_none_change():
    if st.session_state.get("prohibited_none"):
        for i in range(1, 9):
            st.session_state[f"prohibited_{i}"] = False

def on_prohibited_item_change():
    if any(st.session_state.get(f"prohibited_{i}") for i in range(1, 9)):
        st.session_state["prohibited_none"] = False

st.set_page_config(page_title="EU AI Act Engine", layout="centered")
st.title("🇪🇺⚖️ EU AI Act Compliance Tool")
st.markdown(
    """
    **Determine your legal obligations, risk classification, and governance requirements under [Regulation (EU) 2024/1689](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02024R1689-20260727).**

    This interactive diagnostic evaluates your AI software or model against EU AI Act statutory criteria, including
    **Article 2** (Scope), **Article 5** (Prohibited Practices), **Article 6 & Annexes I/III** (High Risk),
    **Article 25** (Role Handover), and **Articles 50–55** (Transparency & General Purpose AI).
    """
)
st.caption("⏱️ **Estimated time:** 3–5 minutes | 📄 **Output:** Downloadable PDF Assessment Report")
st.divider()

# --- 1. ENTITY SELECTOR ---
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

# --- 2. HANDOVER (ART. 25) ---
triggers_handover = False
if not is_provider:
    st.info(f"💡 **Article 25 Check:** Since you selected **{role_str}**, indicate if your activities trigger a legal role transformation:")
    triggers_handover = st.checkbox("I put my name/trademark on an existing system, substantially modify it, or change its intended purpose to high-risk.", help=(
        "Article 25(1): Any distributor, importer, deployer, or other third-party who puts their name or trademark on a high-risk AI system, "
        "makes a substantial modification to it, or modifies the intended purpose of an AI system in such a way that it becomes a high-risk AI system turns into a legal Provider."
    ))

# Role Flag: Handover immediately treats the user as Provider across downstream UI
effective_is_provider_ui = is_provider or triggers_handover

# --- 3. CASCADING HIGH-RISK ASSESSMENT (ART. 6 & ANNEXES) ---
st.header("2. High-Risk Assessment")

is_annex_i_b = False
is_annex_i_a = False
req_third_party = False
is_annex_iii = False
poses_sig_risk = True
show_annex_iii = False

st.markdown("#### Does your AI system fall within Annex I Section B high-risk categories?")
st.caption("Select if your AI system falls within any of the following categories:")

b_1 = st.checkbox("Civil aviation security (Reg 300/2008)", key="b_1", on_change=on_b_item_change)
b_2 = st.checkbox("Two or three-wheel vehicles and quadricycles (Reg 168/2013)", key="b_2", on_change=on_b_item_change)
b_3 = st.checkbox("Agricultural and forestry vehicles (Reg 167/2013)", key="b_3", on_change=on_b_item_change)
b_4 = st.checkbox("Marine equipment (Dir 2014/90/EU)", key="b_4", on_change=on_b_item_change)
b_5 = st.checkbox("Interoperability of the rail systems (Dir 2016/797)", key="b_5", on_change=on_b_item_change)
b_6 = st.checkbox("Motor vehicles and their trailers (Reg 2018/858)", key="b_6", on_change=on_b_item_change)
b_7 = st.checkbox("Civil aviation safety (Reg 2018/1139)", key="b_7", on_change=on_b_item_change)
b_none = st.checkbox("None of the above", key="b_none", on_change=on_b_none_change)

has_b_items = any([b_1, b_2, b_3, b_4, b_5, b_6, b_7])

if has_b_items and not b_none:
    is_annex_i_b = True

elif b_none:
    st.divider()
    st.markdown("#### Does your AI system fall within Annex I Section A high-risk categories?")
    st.caption("Select if your AI system falls within any of the following categories:")

    a_1 = st.checkbox("Toys (Dir 2009/48/EC)", key="a_1", on_change=on_a_item_change)
    a_2 = st.checkbox("Machinery (Dir 2006/42/EC)", key="a_2", on_change=on_a_item_change)
    a_3 = st.checkbox("Lifts (Dir 2014/33/EU)", key="a_3", on_change=on_a_item_change)
    a_4 = st.checkbox("Equipment for explosive atmospheres / ATEX (Dir 2014/34/EU)", key="a_4", on_change=on_a_item_change)
    a_5 = st.checkbox("Radio equipment (Dir 2014/53/EU)", key="a_5", on_change=on_a_item_change)
    a_6 = st.checkbox("Pressure equipment (Dir 2014/68/EU)", key="a_6", on_change=on_a_item_change)
    a_7 = st.checkbox("Recreational and personal watercraft (Dir 2013/53/EU)", key="a_7", on_change=on_a_item_change)
    a_8 = st.checkbox("Cableway installations (Reg 2016/424)", key="a_8", on_change=on_a_item_change)
    a_9 = st.checkbox("Personal protective equipment (Reg 2016/425)", key="a_9", on_change=on_a_item_change)
    a_10 = st.checkbox("Appliances burning gaseous fuels (Reg 2016/426)", key="a_10", on_change=on_a_item_change)
    a_11 = st.checkbox("Medical devices (Reg 2017/745)", key="a_11", on_change=on_a_item_change)
    a_12 = st.checkbox("In vitro diagnostic medical devices (Reg 2017/746)", key="a_12", on_change=on_a_item_change)
    a_none = st.checkbox("None of the above", key="a_none", on_change=on_a_none_change)

    has_a_items = any([a_1, a_2, a_3, a_4, a_5, a_6, a_7, a_8, a_9, a_10, a_11, a_12])

    if has_a_items and not a_none:
        is_annex_i_a = True
        req_third_party = st.radio(
            "Is the product required to undergo a third-party conformity assessment under existing EU product safety laws?",
            ["Yes", "No"],
            index=1,help="Answer YES if an existing EU law listed in Annex I, Section A requires your product to undergo third-party conformity assessment."
        ) == "Yes"

        if not req_third_party:
            show_annex_iii = True

    elif a_none:
        show_annex_iii = True

if show_annex_iii:
    st.divider()
    st.markdown("#### Does your AI system fall within any of the following high-risk categories?")

    iii_1 = st.checkbox("Biometrics (Remote identification, categorization, emotion recognition)", key="iii_1", on_change=on_iii_item_change)
    iii_2 = st.checkbox("Critical infrastructure (Safety components in digital, road, water, gas, heating, electricity)", key="iii_2", on_change=on_iii_item_change)
    iii_3 = st.checkbox("Education and vocational training (Admission, evaluation, test monitoring)", key="iii_3", on_change=on_iii_item_change)
    iii_4 = st.checkbox("Employment, worker management, and self-employment (Recruitment, task allocation, evaluation)", key="iii_4", on_change=on_iii_item_change)
    iii_5 = st.checkbox("Access to essential private and public services (Credit scoring, emergency triage, insurance risk)", key="iii_5", on_change=on_iii_item_change)
    iii_6 = st.checkbox("Law enforcement (Polygraphs, risk assessment, evidence assessment, profiling)", key="iii_6", on_change=on_iii_item_change)
    iii_7 = st.checkbox("Migration, asylum, and border control (Polygraphs, risk assessment, application examination)", key="iii_7", on_change=on_iii_item_change)
    iii_8 = st.checkbox("Administration of justice and democratic processes (Assisting judicial research/decisions, election influence)", key="iii_8", on_change=on_iii_item_change)
    iii_none = st.checkbox("None of the above", key="iii_none", on_change=on_iii_none_change)

    has_iii_items = any([iii_1, iii_2, iii_3, iii_4, iii_5, iii_6, iii_7, iii_8])

    if has_iii_items and not iii_none:
        is_annex_iii = True
        poses_sig_risk = st.radio(
            "Does your AI system pose a significant risk of harm to health, safety, or fundamental rights of natural persons?",
            ["Yes", "No"],
            index=0,
            help=(
            "Article 6(3): An Annex III system is NOT high-risk if it performs narrow procedural tasks, "
            "improves human activity outputs, detects decision patterns without replacing human assessment, "
            "or performs preparatory tasks."
        )
        ) == "Yes"

# =========================================================================
# CALCULATING HIGH RISK STATUS
# =========================================================================

temp_hr = is_annex_i_b or (is_annex_i_a and req_third_party) or (is_annex_iii and poses_sig_risk)

# =========================================================================
# ARTICLE 25 ROLE MUTATION NOTIFICATION BANNER
# =========================================================================
if not is_provider and triggers_handover and temp_hr:
    st.divider()
    st.warning(
        f"⚠️ **ARTICLE 25(1) ROLE TRANSFORMATION DETECTED**\n\n"
        f"Because you indicated rebranding, substantial modification, or intended purpose shift, "
        f"your legal role transforms from **{role_str}** ➔ **PROVIDER**.\n\n"
        f"Further assessment sections will reflect your new role."
    )

# --- 4. TERRITORIAL SCOPE (ART. 2(1)) ---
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
            "My AI system's output is used in the EU",
            "None of the above"
        ]
    )
    if geo_scope_option == "None of the above":
        is_geo_out_of_scope = True

# Flow Control Logic
annex_1_triggered = is_annex_i_b or is_annex_i_a
show_downstream_capabilities = True
annex_1_a_exception_flag = False

if is_geo_out_of_scope:
    st.error("⛔ **OUT OF SCOPE:** Based on your response, this entity/system has no territorial nexus to the EU under Article 2(1), and is out of scope of the regulation.")
    show_downstream_capabilities = False
elif provider_placing_system:
    show_downstream_capabilities = True
elif annex_1_triggered and not req_third_party:
    st.info("ℹ️ **High-Risk Exception Triggered:** Annex I item detected without 3rd-party conformity requirement. High-risk exception obligation attached; evaluation ends here.")
    annex_1_a_exception_flag = True
    show_downstream_capabilities = False

# --- 5. SYSTEM FEATURES & EXCLUSIONS (OPTIONAL/CONDITIONAL) ---
# Default downstream variables to avoid NameError when early exit triggers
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

    st.markdown("#### Does your AI system meet General Purpose AI (GPAI) criteria?")
    gpai_option = st.radio(
    "Select General Purpose AI systemic risk criteria (if applicable):",
    [
        "It has high impact capabilities (evaluated on the basis of appropriate technical tools and methodologies)",
        "The Commission has decided that it has high capabilities or impact based on the criteria set out in Annex XIII",
        "None of the above"
    ],
    help=(
        "Article 51(2): A GPAI model shall be presumed to have high impact capabilities if its cumulative "
        "training computation exceeds 10^25 FLOPs (floating point operations)."
    )
)

    is_gpai_high_impact = (gpai_option != "None of the above")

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
        "Subliminal techniques, manipulation, and deception",
        key="prohibited_1",
        on_change=on_prohibited_item_change
    )
    prohibited_2 = st.checkbox(
        "Exploiting vulnerabilities (e.g., age, disability, socio-economic situation)",
        key="prohibited_2",
        on_change=on_prohibited_item_change
    )
    prohibited_3 = st.checkbox(
        "Biometric categorisation to deduce sensitive/protected traits",
        key="prohibited_3",
        on_change=on_prohibited_item_change
    )
    prohibited_4 = st.checkbox(
        "Social scoring leading to detrimental or unfavourable treatment",
        key="prohibited_4",
        on_change=on_prohibited_item_change
    )
    prohibited_5 = st.checkbox(
        "Predictive policing based solely on profiling or personality traits",
        key="prohibited_5",
        on_change=on_prohibited_item_change
    )
    prohibited_6 = st.checkbox(
        "Expanding facial recognition databases via untargeted CCTV or web scraping",
        key="prohibited_6",
        on_change=on_prohibited_item_change
    )
    prohibited_7 = st.checkbox(
        "Emotion recognition in the workplace or educational institutions (except for medical or safety reasons)",
        key="prohibited_7",
        on_change=on_prohibited_item_change
    )
    prohibited_8 = st.checkbox(
        "Real-time remote biometric identification in publicly accessible spaces for law enforcement",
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


# FRIA applies to anyone whose INITIAL role was Deployer and system is High-Risk
if temp_hr and role_str == Role.DEPLOYER.value and not triggers_handover:
    st.subheader("Fundamental Rights Impact Assessment (Art. 27)")
    is_public_body = st.checkbox("Are you a body governed by public law or a private entity providing public services?")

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
        is_public_body_or_service=is_public_body
    )

    ctx = ComplianceContext(role=Role(role_str), system=sys_chars)
    # Save the evaluated pipeline output in session state so it survives reruns
    st.session_state.ctx = run_pipeline(ctx)

# --- DISPLAY RESULTS (Persists across widget interactions) ---
def get_severity_rank(ob) -> int:
    """Returns numerical severity rank for sorting obligations (1 = Most Severe)."""
    art = ob.article

    # 1. Prohibited Practice (Article 5)
    if art == "Article 5" or (art.startswith("Article 5") and not any(x in art for x in ["50", "51", "53"])):
        return 1
    # 2. High-Risk / Handover / Exception (Article 6, Article 25, Art 6(1))
    if ("Article 6" in art and "6(3)" not in art) or "Article 25" in art:
        return 2
    # 3. FRIA (Article 27)
    if "Article 27" in art:
        return 3
    # 4. General Purpose AI (Article 51, Article 53)
    if "Article 51" in art or "Article 53" in art:
        return 4
    # 5. Specific Transparency (Article 50)
    if "Article 50" in art:
        return 5
    # 6. NCA Notification (Article 6(3))
    if "Article 6(3)" in art:
        return 6
    # 7. AI Literacy Baseline (Article 4)
    if "Article 4" in art:
        return 7
    return 99

def get_obligation_badge(ob) -> str:
    """Returns distinct icon badge based on severity rank."""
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

    # =========================================================================
    # 1. SCOPE & ROLE STATUS BANNER
    # =========================================================================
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

        # =========================================================================
        # 2. RISK TIER CLASSIFICATION CARDS
        # =========================================================================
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
                    "### ⚠️ HIGH RISK — Statutory Requirements Apply\n\n"
                    "This system is classified as **High Risk**. Before placing on the market or putting into service, "
                    "you must implement compliance framework according to Section 2 of the Regulation:\n\n"
                    "* **Risk Management System** (Article 9)\n"
                    "* **Data & Data Governance** (Article 10)\n"
                    "* **Technical Documentation** (Article 11)\n"
                    "* **Automatic Record-Keeping / Logging** (Article 12)\n"
                    "* **Transparency and Provision of Information to Developers** (Article 14)\n"
                    "* **Human Oversight Architecture** (Article 14)\n"
                    "* **Accuracy, Robustness & Cybersecurity** (Article 15)"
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

        # =========================================================================
        # 3. MANDATORY OBLIGATIONS (Expandable Accordions)
        # =========================================================================
        # =========================================================================
        # 3. MANDATORY OBLIGATIONS (Sorted by Severity)
        # =========================================================================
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

        # =========================================================================
        # 4. EXPORT / REPORT DOWNLOAD
        # =========================================================================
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
    Organizations should consult qualified legal professionals regarding specific regulatory compliance strategies.
    """
)

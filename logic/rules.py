from dataclasses import dataclass, field
from enum import Enum
from typing import List, Set

class Role(Enum):
    PROVIDER = "Provider"
    DEPLOYER = "Deployer"
    IMPORTER = "Importer"
    DISTRIBUTOR = "Distributor"

@dataclass
class SystemCharacteristics:
    # --- 1. HANDOVER (Art. 25) ---
    triggers_handover: bool = False

    # --- 2. HIGH RISK (Art. 6 & Annexes) ---
    is_annex_i_b: bool = False
    is_annex_i_a: bool = False
    requires_third_party_conformity: bool = False
    is_annex_iii: bool = False
    poses_significant_risk: bool = True  # Defaults to True for Annex III unless proven otherwise

    # --- Territorial Scope Flags (Art. 2(1)) ---
    is_geo_out_of_scope: bool = False
    provider_placing_system: bool = False
    annex_1_a_exception: bool = False

    # --- 3. GPAI (Arts. 51-56) ---
    is_gpai_high_impact: bool = False

    # --- 4. EXCLUSIONS (Art. 2) ---
    is_military_only: bool = False
    is_public_authority_intl_coop: bool = False
    is_pure_lab_rd: bool = False
    is_open_source_exempt: bool = False
    is_purely_personal: bool = False

    # --- 5. PROHIBITED (Art. 5) ---
    is_prohibited_practice: bool = False

    # --- 6. TRANSPARENCY (Art. 50) ---
    provider_interacts_humans: bool = False
    provider_generates_synthetic: bool = False
    deployer_deepfakes: bool = False
    deployer_public_interest_text: bool = False
    deployer_emotion_biometric: bool = False

    # --- 7. FRIA (Art. 27) ---
    is_public_body_or_service: bool = False


@dataclass
class Obligation:
    article: str
    title: str
    description: str

@dataclass
class ComplianceContext:
    role: Role
    system: SystemCharacteristics
    initial_role: Role = None
    is_in_scope: bool = True
    scope_reason: str = "In Scope under Article 2."
    risk_tiers: Set[str] = field(default_factory=set)
    obligations: List[Obligation] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def __post_init__(self):
        if self.initial_role is None:
            self.initial_role = self.role

    def add_obligation(self, article: str, title: str, description: str):
        self.obligations.append(Obligation(article, title, description))


def evaluate_exclusions(ctx: ComplianceContext) -> ComplianceContext:
    # 1. Geographic Out of Scope check
    if ctx.system.is_geo_out_of_scope:
        ctx.is_in_scope = False
        ctx.scope_reason = "Excluded under Article 2(1): No territorial nexus to the EU."
        return ctx

    # 2. Provider placing AI system on EU market -> GPAI baseline obligation
    if ctx.system.provider_placing_system:
        ctx.add_obligation(
            article="Article 53",
            title="General Purpose AI Provider Duty",
            description="Placing an AI system on the EU market triggers baseline General Purpose AI model / provider obligations where applicable."
        )

    # 3. Annex I Product Safety Exception obligation
    if ctx.system.annex_1_a_exception:
        ctx.add_obligation(
            article="Article 6(1) Exception",
            title="Annex I Product Safety High-Risk Exception",
            description="System is subject to Annex I harmonized product safety legislation exception rules under Article 6(1)."
        )

    if ctx.system.is_military_only:
        ctx.is_in_scope = False; ctx.scope_reason = "Excluded: Exclusive Military/Defence purpose."
    elif ctx.system.is_public_authority_intl_coop:
        ctx.is_in_scope = False; ctx.scope_reason = "Excluded: Public Authorities in intl. cooperation."
    elif ctx.system.is_pure_lab_rd:
        ctx.is_in_scope = False; ctx.scope_reason = "Excluded: Pure AI Research & Development."
    elif ctx.role == Role.DEPLOYER and ctx.system.is_purely_personal:
        ctx.is_in_scope = False; ctx.scope_reason = "Excluded: Purely Personal/Household Deployer Use."
    elif ctx.system.is_open_source_exempt:
        ctx.scope_reason = "In Scope (Open Source partial exemption applies)."

    return ctx

def evaluate_prohibited(ctx: ComplianceContext) -> ComplianceContext:
    if not ctx.is_in_scope or ctx.system.annex_1_a_exception:
        return ctx

    if ctx.system.is_prohibited_practice:
        ctx.risk_tiers.add("UNACCEPTABLE_RISK")
        ctx.add_obligation("Article 5", "Prohibited Practice", "This AI system cannot be placed on the EU market.")
    return ctx

def evaluate_high_risk_and_handover(ctx: ComplianceContext) -> ComplianceContext:
    if not ctx.is_in_scope or "UNACCEPTABLE_RISK" in ctx.risk_tiers or ctx.system.annex_1_a_exception:
        return ctx

    is_high_risk = False

    # Check Annex I Sec B
    if ctx.system.is_annex_i_b:
        is_high_risk = True
    # Check Annex I Sec A (Only High Risk if 3rd party conformity applies)
    elif ctx.system.is_annex_i_a and ctx.system.requires_third_party_conformity:
        is_high_risk = True
    # Check Annex III (Only High Risk if it poses significant risk)
    elif ctx.system.is_annex_iii:
        if ctx.system.poses_significant_risk:
            is_high_risk = True
        else:
            # Art 6(3) NCA Notification for Providers
            if ctx.role == Role.PROVIDER or (ctx.initial_role != Role.PROVIDER and ctx.system.triggers_handover):
                ctx.add_obligation("Article 6(3)", "Notify NCA", "System falls under Annex III but does not pose significant risk. You must document this and notify the National Competent Authority.")

    if is_high_risk:
        ctx.risk_tiers.add("HIGH_RISK")
        ctx.add_obligation("Article 6", "High-Risk Requirements", "Must establish Risk Management, Data Governance, Technical Docs, Human Oversight, and Cybersecurity.")

        # Article 25 Handover Mutation
        if ctx.initial_role != Role.PROVIDER and ctx.system.triggers_handover:
            ctx.role = Role.PROVIDER
            ctx.warnings.append("Article 25 Handover Triggered: You are legally considered the PROVIDER.")
    else:
        # Note if handover was requested on a non-high-risk system
        if ctx.initial_role != Role.PROVIDER and ctx.system.triggers_handover:
            ctx.warnings.append("Article 25 Note: Handover checked, but Article 16 Provider duties were NOT triggered because the system is not classified as High-Risk under Article 6.")

    return ctx

def evaluate_gpai(ctx: ComplianceContext) -> ComplianceContext:
    if not ctx.is_in_scope or ctx.system.annex_1_a_exception:
        return ctx

    if ctx.system.is_gpai_high_impact:
        ctx.risk_tiers.add("SYSTEMIC_RISK")
        ctx.add_obligation("Article 51", "GPAI with Systemic Risk", "Subject to model evaluation, adversarial testing, and incident reporting.")
    return ctx

def evaluate_transparency_and_fria(ctx: ComplianceContext) -> ComplianceContext:
    if not ctx.is_in_scope or "UNACCEPTABLE_RISK" in ctx.risk_tiers or ctx.system.annex_1_a_exception:
        return ctx

    # Provider Transparency (Runs if role is Provider or mutated to Provider via Handover)
    if ctx.role == Role.PROVIDER:
        if ctx.system.provider_interacts_humans:
            ctx.risk_tiers.add("LIMITED_RISK")
            ctx.add_obligation("Article 50(1)", "Transparency: Natural Persons", "Inform natural persons they are interacting with an AI.")
        if ctx.system.provider_generates_synthetic:
            ctx.risk_tiers.add("LIMITED_RISK")
            ctx.add_obligation("Article 50(2)", "Transparency: Synthetic Content", "Mark AI outputs in a machine-readable format.")

    # Deployer Transparency (Runs only if role remains Deployer)
    if ctx.role == Role.DEPLOYER:
        if ctx.system.deployer_deepfakes or ctx.system.deployer_public_interest_text:
            ctx.risk_tiers.add("LIMITED_RISK")
            ctx.add_obligation("Article 50(4)", "Transparency: Content Resemblance", "Disclose that the content was artificially generated.")
        if ctx.system.deployer_emotion_biometric:
            ctx.risk_tiers.add("LIMITED_RISK")
            ctx.add_obligation("Article 50(3)", "Transparency: Emotion & Biometric", "Inform exposed persons about the operation of the system.")

    # FRIA (Article 27) - Applies to Deployers of High-Risk systems
    if "HIGH_RISK" in ctx.risk_tiers and ctx.initial_role == Role.DEPLOYER and ctx.system.is_public_body_or_service:
        ctx.add_obligation("Article 27", "Fundamental Rights Impact Assessment (FRIA)", "Must conduct and document a FRIA before deploying the high-risk system.")

    if not ctx.risk_tiers:
        ctx.risk_tiers.add("MINIMAL_RISK")

    return ctx

def evaluate_baseline(ctx: ComplianceContext) -> ComplianceContext:
    if ctx.is_in_scope and ctx.role in [Role.PROVIDER, Role.DEPLOYER]:
        ctx.add_obligation("Article 4", "AI Literacy", "Ensure sufficient level of AI literacy for staff.")
    return ctx

def run_pipeline(ctx: ComplianceContext) -> ComplianceContext:
    ctx = evaluate_exclusions(ctx)
    ctx = evaluate_prohibited(ctx)
    ctx = evaluate_high_risk_and_handover(ctx)
    ctx = evaluate_gpai(ctx)
    ctx = evaluate_transparency_and_fria(ctx)
    ctx = evaluate_baseline(ctx)
    return ctx

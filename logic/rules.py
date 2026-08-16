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
    # --- HANDOVER ---
    triggers_handover: bool = False

    # --- HIGH RISK ---
    is_annex_i_b: bool = False
    is_annex_i_a: bool = False
    requires_third_party_conformity: bool = False
    is_annex_iii: bool = False
    poses_significant_risk: bool = True
    is_profiling: bool = False  # Article 6(3) override

    # --- Territorial Scope Flags ---
    is_geo_out_of_scope: bool = False
    provider_placing_system: bool = False
    annex_1_a_exception: bool = False

    # --- GPAI ---
    is_gpai_high_impact: bool = False

    # --- EXCLUSIONS ---
    is_military_only: bool = False
    is_public_authority_intl_coop: bool = False
    is_pure_lab_rd: bool = False
    is_open_source_exempt: bool = False
    is_purely_personal: bool = False

    # --- PROHIBITED ---
    is_prohibited_practice: bool = False

    # --- TRANSPARENCY ---
    provider_interacts_humans: bool = False
    provider_generates_synthetic: bool = False
    deployer_deepfakes: bool = False
    deployer_public_interest_text: bool = False
    deployer_emotion_biometric: bool = False

    # --- FRIA ---
    is_public_body_or_service: bool = False
    is_credit_or_insurance_pricing: bool = False  # Article 27(1)(b)-(c)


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
    is_in_scope: bool = None
    scope_reason: str = "In Scope under Article 2."
    risk_tiers: Set[str] = field(default_factory=set)
    obligations: List[Obligation] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def __post_init__(self):
        if self.initial_role is None:
            self.initial_role = self.role
        if self.is_in_scope is None:
            self.is_in_scope = True

    def add_obligation(self, article: str, title: str, description: str):
        self.obligations.append(Obligation(article, title, description))


def evaluate_exclusions(ctx: ComplianceContext) -> ComplianceContext:
    # 1. Geographic & Subject-Matter Scope Exclusions
    if ctx.system.is_geo_out_of_scope:
        ctx.is_in_scope = False
        ctx.scope_reason = "Excluded under Article 2(1): No territorial nexus to the EU."
        return ctx

    if ctx.system.is_military_only:
        ctx.is_in_scope = False
        ctx.scope_reason = "Excluded under Article 2(3): Exclusive military/defence purpose."
        return ctx
    elif ctx.system.is_public_authority_intl_coop:
        ctx.is_in_scope = False
        ctx.scope_reason = "Excluded under Article 2(4): Public authorities under international law enforcement cooperation."
        return ctx
    elif ctx.system.is_pure_lab_rd:
        ctx.is_in_scope = False
        ctx.scope_reason = "Excluded under Article 2(6): Pure AI research, development, and prototyping prior to placing on market."
        return ctx
    elif ctx.role == Role.DEPLOYER and ctx.system.is_purely_personal:
        ctx.is_in_scope = False
        ctx.scope_reason = "Excluded under Article 2(10): Purely personal, non-professional activity."
        return ctx
    elif ctx.system.is_open_source_exempt:
        ctx.scope_reason = "In Scope under Article 2(12) (Open Source partial exemption applies)."

    # 2. Informational Annex I Product Safety Derogation Note
    if ctx.system.annex_1_a_exception:
        ctx.add_obligation(
            article="Article 6(1) Exception",
            title="Annex I Product Safety High-Risk Exception",
            description=(
                "System is an Annex I product not requiring 3rd-party conformity assessment. "
                "It is exempt from Chapter III via Annex I, but general statutory duties and "
                "potential Annex III classifications still apply."
            )
        )

    return ctx


def evaluate_prohibited(ctx: ComplianceContext) -> ComplianceContext:
    # Article 5 applies unconditionally to all systems within territorial/material scope
    if not ctx.is_in_scope:
        return ctx

    if ctx.system.is_prohibited_practice:
        ctx.risk_tiers = {"UNACCEPTABLE_RISK"}
        # Prohibited practices override all downstream obligations
        ctx.obligations = [
            Obligation(
                article="Article 5",
                title="Prohibited Practice",
                description="This AI system involves prohibited practices and cannot be placed on the EU market, put into service, or used."
            )
        ]
    return ctx


def evaluate_high_risk_and_handover(ctx: ComplianceContext) -> ComplianceContext:
    if not ctx.is_in_scope or "UNACCEPTABLE_RISK" in ctx.risk_tiers:
        return ctx

    is_high_risk = False

    # Annex I Section B
    if ctx.system.is_annex_i_b:
        is_high_risk = True

    # Annex I Section A
    if ctx.system.is_annex_i_a and ctx.system.requires_third_party_conformity:
        is_high_risk = True

    # Annex III Assessment
    if ctx.system.is_annex_iii:
        if ctx.system.poses_significant_risk or ctx.system.is_profiling:
            is_high_risk = True
        else:
            # Art 6(3) Derogation Documentation & Notification
            if ctx.role == Role.PROVIDER or ctx.system.triggers_handover:
                ctx.add_obligation(
                    article="Article 6(3)",
                    title="NCA Notification & Derogation Record",
                    description="System falls under Annex III but does not pose a significant risk and does not perform profiling. You must document this assessment and register/notify the National Competent Authority."
                )

    if is_high_risk:
        ctx.risk_tiers.add("HIGH_RISK")
        ctx.add_obligation(
            article="Article 6",
            title="High-Risk AI System Requirements",
            description="Mandatory compliance with Chapter III: Risk Management (Art 9), Data Governance (Art 10), Technical Docs (Art 11), Logging (Art 12), Human Oversight (Art 14), Accuracy & Cybersecurity (Art 15)."
        )

    # Article 25 Handover
    if ctx.initial_role != Role.PROVIDER and ctx.system.triggers_handover:
        if is_high_risk:
            ctx.role = Role.PROVIDER
            ctx.warnings.append("Article 25(1) Handover Triggered: Your legal role has transformed to PROVIDER of a High-Risk AI system.")
        else:
            # Non-high-risk systems do NOT trigger Article 25 role transformation
            if ctx.initial_role != Role.PROVIDER and ctx.system.triggers_handover:
                ctx.warnings.append(f"Article 25 Note: Rebranding/modification noted, but Article 25 Provider transformation only applies to High-Risk systems. Your role remains {ctx.initial_role.value}.")
    return ctx


def evaluate_gpai(ctx: ComplianceContext) -> ComplianceContext:
    if not ctx.is_in_scope or "UNACCEPTABLE_RISK" in ctx.risk_tiers:
        return ctx

    # Chapter V applies to Providers placing GPAI models on the market
    if ctx.role == Role.PROVIDER and ctx.system.is_gpai_high_impact:
        ctx.risk_tiers.add("SYSTEMIC_RISK")
        ctx.add_obligation(
            article="Article 55",
            title="GPAI Model with Systemic Risk",
            description="Mandatory model evaluations, red-teaming adversarial testing, systemic risk tracking, cybersecurity safeguards, and serious incident reporting to the AI Office."
        )
        ctx.add_obligation(
            article="Article 53",
            title="GPAI Baseline Model Governance",
            description="Maintain technical documentation, provide downstream integration summaries/APIs, implement copyright compliance policies, and publish training data summaries."
        )
    return ctx


def evaluate_transparency_and_fria(ctx: ComplianceContext) -> ComplianceContext:
    if not ctx.is_in_scope or "UNACCEPTABLE_RISK" in ctx.risk_tiers:
        return ctx

    # Provider Transparency
    if ctx.role == Role.PROVIDER:
        if ctx.system.provider_interacts_humans:
            ctx.risk_tiers.add("LIMITED_RISK")
            ctx.add_obligation("Article 50(1)", "Transparency: AI-Human Interaction", "Inform natural persons that they are interacting with an AI system.")
        if ctx.system.provider_generates_synthetic:
            ctx.risk_tiers.add("LIMITED_RISK")
            ctx.add_obligation("Article 50(2)", "Transparency: Synthetic Content", "Mark AI outputs in a machine-readable format and ensure synthetic content detection.")

    # Deployer Transparency
    if ctx.role == Role.DEPLOYER:
        if ctx.system.deployer_deepfakes or ctx.system.deployer_public_interest_text:
            ctx.risk_tiers.add("LIMITED_RISK")
            ctx.add_obligation("Article 50(4)", "Transparency: Deepfakes & Public Text", "Disclose that text/audio/visual content has been artificially generated or manipulated.")
        if ctx.system.deployer_emotion_biometric:
            ctx.risk_tiers.add("LIMITED_RISK")
            ctx.add_obligation("Article 50(3)", "Transparency: Emotion Recognition & Biometrics", "Inform exposed natural persons about the operation of the biometric/emotion recognition system.")

    # FRIA - Applies ONLY to Annex III Deployers
    if "HIGH_RISK" in ctx.risk_tiers and ctx.system.is_annex_iii and ctx.initial_role == Role.DEPLOYER and not ctx.system.triggers_handover:
        triggers_fria = ctx.system.is_public_body_or_service or ctx.system.is_credit_or_insurance_pricing
        if triggers_fria:
            ctx.add_obligation(
                article="Article 27",
                title="Fundamental Rights Impact Assessment (FRIA)",
                description="Prior to deploying this Annex III high-risk AI system, you must conduct and document a Fundamental Rights Impact Assessment and notify the market surveillance authority."
            )

    if not ctx.risk_tiers:
        ctx.risk_tiers.add("MINIMAL_RISK")

    return ctx


def evaluate_baseline(ctx: ComplianceContext) -> ComplianceContext:
    if ctx.is_in_scope and ctx.role in [Role.PROVIDER, Role.DEPLOYER]:
        ctx.add_obligation("Article 4", "AI Literacy", "Ensure staff and persons dealing with AI operations have an adequate level of AI literacy.")
    return ctx


def run_pipeline(ctx: ComplianceContext) -> ComplianceContext:
    ctx = evaluate_exclusions(ctx)
    ctx = evaluate_prohibited(ctx)

    # Short-circuit: Prohibited practices override all downstream compliance tracks
    if "UNACCEPTABLE_RISK" in ctx.risk_tiers:
        return ctx

    ctx = evaluate_high_risk_and_handover(ctx)
    ctx = evaluate_gpai(ctx)
    ctx = evaluate_transparency_and_fria(ctx)
    ctx = evaluate_baseline(ctx)
    return ctx

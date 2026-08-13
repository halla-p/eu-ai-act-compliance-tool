# tests/test_rules.py

import pytest
from logic.rules import Role, SystemCharacteristics, ComplianceContext, run_pipeline


# =========================================================================
# 1. TERRITORIAL SCOPE & EXCLUSIONS (Art. 2)
# =========================================================================

def test_territorial_out_of_scope():
    """Systems with no territorial nexus to the EU must be flagged Out of Scope."""
    sys = SystemCharacteristics(is_geo_out_of_scope=True)
    ctx = ComplianceContext(role=Role.DISTRIBUTOR, system=sys)
    result = run_pipeline(ctx)

    assert result.is_in_scope is False
    assert "Article 2(1)" in result.scope_reason


def test_military_exclusion():
    """Systems used exclusively for military/defence purposes are excluded."""
    sys = SystemCharacteristics(is_military_only=True)
    ctx = ComplianceContext(role=Role.PROVIDER, system=sys)
    result = run_pipeline(ctx)

    assert result.is_in_scope is False
    assert "Military" in result.scope_reason


# =========================================================================
# 2. PROHIBITED PRACTICES (Art. 5)
# =========================================================================

def test_prohibited_practice_unacceptable_risk():
    """Selecting any prohibited practice must attach UNACCEPTABLE_RISK and Article 5."""
    sys = SystemCharacteristics(is_prohibited_practice=True)
    ctx = ComplianceContext(role=Role.PROVIDER, system=sys)
    result = run_pipeline(ctx)

    assert result.is_in_scope is True
    assert "UNACCEPTABLE_RISK" in result.risk_tiers
    assert any(ob.article == "Article 5" for ob in result.obligations)


# =========================================================================
# 3. HIGH-RISK CLASSIFICATIONS (Art. 6 & Annexes)
# =========================================================================

def test_annex_i_b_high_risk():
    """Annex I Section B product safety safety components are high risk."""
    sys = SystemCharacteristics(is_annex_i_b=True)
    ctx = ComplianceContext(role=Role.PROVIDER, system=sys)
    result = run_pipeline(ctx)

    assert "HIGH_RISK" in result.risk_tiers
    assert any(ob.article == "Article 6" for ob in result.obligations)


def test_annex_i_a_third_party_high_risk():
    """Annex I Section A requires 3rd-party conformity to be classified high risk."""
    sys = SystemCharacteristics(
        is_annex_i_a=True,
        requires_third_party_conformity=True
    )
    ctx = ComplianceContext(role=Role.PROVIDER, system=sys)
    result = run_pipeline(ctx)

    assert "HIGH_RISK" in result.risk_tiers


def test_annex_i_a_exception():
    """Annex I Section A without 3rd-party conformity attaches Art. 6(1) exception."""
    sys = SystemCharacteristics(
        is_annex_i_a=True,
        requires_third_party_conformity=False,
        annex_1_a_exception=True
    )
    ctx = ComplianceContext(role=Role.PROVIDER, system=sys)
    result = run_pipeline(ctx)

    assert any(ob.article == "Article 6(1) Exception" for ob in result.obligations)


def test_annex_iii_significant_risk():
    """Annex III system with significant risk is High Risk."""
    sys = SystemCharacteristics(
        is_annex_iii=True,
        poses_significant_risk=True
    )
    ctx = ComplianceContext(role=Role.DEPLOYER, system=sys)
    result = run_pipeline(ctx)

    assert "HIGH_RISK" in result.risk_tiers


def test_annex_iii_no_significant_risk_nca_notice():
    """Annex III without significant risk attaches Article 6(3) NCA notification."""
    sys = SystemCharacteristics(
        is_annex_iii=True,
        poses_significant_risk=False
    )
    ctx = ComplianceContext(role=Role.PROVIDER, system=sys)
    result = run_pipeline(ctx)

    assert "HIGH_RISK" not in result.risk_tiers
    assert any(ob.article == "Article 6(3)" for ob in result.obligations)


# =========================================================================
# 4. ARTICLE 25 ROLE MUTATION (HANDOVER)
# =========================================================================

def test_article_25_role_mutation_on_high_risk():
    """Deployer checking handover on a High-Risk system mutates role to Provider."""
    sys = SystemCharacteristics(
        triggers_handover=True,
        is_annex_iii=True,
        poses_significant_risk=True
    )
    ctx = ComplianceContext(role=Role.DEPLOYER, system=sys)
    result = run_pipeline(ctx)

    assert result.initial_role == Role.DEPLOYER
    assert result.role == Role.PROVIDER
    assert "HIGH_RISK" in result.risk_tiers
    assert any("Article 25 Handover" in w for w in result.warnings)


def test_article_25_handover_on_minimal_risk_does_not_mutate():
    """Deployer checking handover on a minimal-risk system does NOT mutate role."""
    sys = SystemCharacteristics(triggers_handover=True)
    ctx = ComplianceContext(role=Role.DEPLOYER, system=sys)
    result = run_pipeline(ctx)

    assert result.role == Role.DEPLOYER
    assert any("Article 25 Note" in w for w in result.warnings)


# =========================================================================
# 5. GENERAL PURPOSE AI (GPAI - Arts. 51-56)
# =========================================================================

def test_gpai_systemic_risk():
    """High-impact GPAI model triggers Article 51 Systemic Risk obligation."""
    sys = SystemCharacteristics(is_gpai_high_impact=True)
    ctx = ComplianceContext(role=Role.PROVIDER, system=sys)
    result = run_pipeline(ctx)

    assert "SYSTEMIC_RISK" in result.risk_tiers
    assert any(ob.article == "Article 51" for ob in result.obligations)


# =========================================================================
# 6. TRANSPARENCY & FRIA (Arts. 27 & 50)
# =========================================================================

def test_deployer_handover_gets_provider_transparency_and_fria():
    """When handover mutates a Deployer to Provider, Provider transparency (Art 50(2)) and FRIA (Art 27) apply."""
    sys = SystemCharacteristics(
        triggers_handover=True,
        is_annex_iii=True,
        poses_significant_risk=True,
        provider_generates_synthetic=True,  # UI presents Provider options once handover is checked
        is_public_body_or_service=True
    )
    ctx = ComplianceContext(role=Role.DEPLOYER, system=sys)
    result = run_pipeline(ctx)

    # 1. Role mutates from Deployer -> Provider
    assert result.role == Role.PROVIDER

    # 2. Receives Provider Transparency (Art 50(2))
    assert any(ob.article == "Article 50(2)" for ob in result.obligations)

    # 3. Retains initial Deployer duty for FRIA (Art 27)
    assert any(ob.article == "Article 27" for ob in result.obligations)

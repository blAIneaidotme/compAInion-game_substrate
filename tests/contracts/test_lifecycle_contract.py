"""Synthetic acceptance checks for CGS-DATA-001 v0.3; never production behavior."""

import pytest

from tests.contracts.lifecycle_model import Kind, LifecycleModel, Privacy, Recovery


def world(two=True):
    m = LifecycleModel()
    m.create_companion("A", "creator-1", {"warmth": 2}, "share adventures")
    if two:
        m.create_companion("B", "creator-1", {"warmth": 8}, "support friends")
    return m


def experience(m, ident="e1", owner="A", event="event-1", claims=None, provenance="direct_participation"):
    claims = claims or {ident + "-share": ("ordinary adventure", Privacy.SHAREABLE, None, False)}
    m.record_experience(ident, owner, event, claims, provenance=provenance)
    return ident


def finish_recovery(r):
    for phase in Recovery.ORDER:
        r.step(phase)


# C01–C08, C11–C14: identity, continuity, privacy, relationships, and context.

def test_C01_transfer_preserves_full_eligible_continuity():
    """Setup A with personality, purpose, preferences, experience and A→B; transfer A."""
    m = world(); experience(m); m.set_relationship("A", "B", {"trust": 3})
    before = (m.companions["A"].personality_versions[:], m.companions["A"].purpose,
              m.experiences["e1"].companion_id, m.relationships[("A", "B")].copy())
    m.companions["A"].preferences["humor"] = "dry"
    m.transfer("A", "creator-2")
    after = (m.companions["A"].personality_versions, m.companions["A"].purpose,
             m.experiences["e1"].companion_id, m.relationships[("A", "B")])
    assert after == before and m.companions["A"].preferences["humor"] == "dry", \
        "C01: transfer changed identity-owned continuity or attribution"


def test_C02_transfer_can_disable_prior_context_without_deleting_history():
    """Setup retained history, transfer with fresh context, then ordinary recall."""
    m = world(False); experience(m)
    m.transfer("A", "creator-2", fresh_context=True)
    assert not m.ordinary_recall("A") and not m.experiences["e1"].deleted, \
        "C02: fresh context must exclude ordinary retrieval while retaining history"


def test_C03_context_reset_is_not_deletion():
    """Setup shareable history and reset selected claim from active context."""
    m = world(False); experience(m)
    m.exclude_context("A", {"e1-share"})
    assert not m.ordinary_recall("A") and not m.experiences["e1"].deleted, \
        "C03: reset must hide selected context without deleting the source record"


def test_C04_deletion_after_reset_removes_source_and_projection():
    """Setup a reset companion with a derived cache, then delete its source."""
    m = world(False); experience(m)
    m.add_artifact("cache", "A", Kind.CACHE, {"e1"}, "ordinary adventure")
    m.exclude_context("A", {"e1-share"})
    result = m.delete_experience("e1", "del-1")
    assert m.experiences["e1"].deleted and m.retrieve_artifact("cache") is None \
        and "cache" in result.invalidated, "C04: reset was mistaken for deletion or derivative survived"


def test_C05_previous_creator_private_claim_is_not_recalled():
    """Setup one shareable anecdote and one private detail from the prior creator."""
    m = world(False)
    experience(m, claims={"funny": ("missed the jump", Privacy.SHAREABLE, "creator-1", False),
                          "secret": ("private conversation", Privacy.CREATOR_PRIVATE, "creator-1", False)})
    m.transfer("A", "creator-2")
    visible = {c.claim_id for c in m.ordinary_recall("A")}
    assert visible == {"funny"}, f"C05: continuity filter leaked or erased claims: {visible}"


def test_C06_cross_game_recall_preserves_source_provenance():
    """Setup an FFXI anecdote and query an analogous synthetic Skyrim experience."""
    m = world(False)
    experience(m, "ffxi", event="ffxi-run", claims={"ffxi-claim": ("pulled a bad route", Privacy.SHAREABLE, None, False)})
    experience(m, "skyrim", event="skyrim-run", claims={"sky-claim": ("new player made a similar mistake", Privacy.SHAREABLE, None, False)})
    recalled = m.ordinary_recall("A")
    assert any(c.claim_id == "ffxi-claim" and m.experiences[c.source_id].event_id == "ffxi-run" for c in recalled), \
        "C06: cross-game analogy lost source event attribution"


def test_C07_relationship_perspectives_are_directional_and_independent():
    """Setup different A→B and B→A records and change only A's direction."""
    m = world(); m.set_relationship("A", "B", {"trust": 2}); m.set_relationship("B", "A", {"trust": 7})
    m.set_relationship("A", "B", {"trust": 3})
    assert m.relationships["A", "B"]["trust"] == 3 and m.relationships["B", "A"]["trust"] == 7, \
        "C07: one companion's relationship update overwrote the other direction"


def test_C08_creator_account_deletion_does_not_delete_transferred_companion():
    """Setup account disposition and explicitly transfer before creator account deletion."""
    m = world(False); experience(m); m.transfer("A", "creator-2"); m.account_deleted.add("creator-1")
    assert "A" in m.companions and not m.experiences["e1"].deleted and m.companions["A"].creator_id == "creator-2", \
        "C08: creator account deletion cascaded to independently disposed companion data"


def test_C09_correction_invalidates_and_rebuilds_dependent_projection():
    """Setup claim and summary, correct source, remove old support, rebuild from correction."""
    m = world(False); experience(m, claims={"c": ("wrong route", Privacy.SHAREABLE, None, False)})
    m.add_artifact("summary", "A", Kind.SUMMARY, {"e1"}, "wrong route")
    m.correct_experience("e1", "e2", {"c2": ("safe route", Privacy.SHAREABLE, None, False)})
    m.delete_experience("e1", "correction-retire-old")
    assert m.retrieve_artifact("summary") is None, "C09: stale projection remained retrievable after correction"
    assert m.rebuild_artifact("summary", {"e2"}) and m.retrieve_artifact("summary") == "safe route", \
        "C09: corrected projection was not rebuilt from current evidence"


def test_C10_restore_reconciles_deletions_before_activation():
    """Setup backup containing e1 and a newer valid deletion manifest."""
    r = Recovery({"e1", "e2"}, {"valid": True, "sequence": 11, "deleted": {"e1"}}, 10)
    finish_recovery(r)
    assert "e1" not in r.staged and r.operational, "C10: deleted record resurrected or valid recovery did not activate"


def test_C11_transfer_filters_private_detail_but_retains_shareable_history():
    """Setup mixed claims in one experience and transfer to a new creator."""
    m = world(False)
    experience(m, claims={"anecdote": ("missed the jump", Privacy.SHAREABLE, "creator-1", False),
                          "private": ("unrelated private detail", Privacy.CREATOR_PRIVATE, "creator-1", False)})
    m.transfer("A", "creator-2")
    got = {c.claim_id for c in m.ordinary_recall("A")}
    assert got == {"anecdote"}, f"C11: privacy filtering erased shareable history or disclosed private detail: {got}"


def test_C12_creator_private_content_stays_restricted_from_recall_and_export_scope():
    """Setup a transferred companion and request ordinary and authorized historical recall."""
    m = world(False); experience(m, claims={"private": ("private detail", Privacy.CREATOR_PRIVATE, "creator-1", False)})
    m.transfer("A", "creator-2")
    assert not m.ordinary_recall("A") and not m.historical_recall("A", {"private"}, authorized=True), \
        "C12: authorized recall bypassed default creator-private restriction"


def test_C13_context_reset_preserves_personality_and_identity():
    """Setup personality history and experience, then exclude the experience."""
    m = world(False); experience(m); m.revise_personality("A", {"warmth": 4})
    identity = m.companions["A"].companion_id
    m.exclude_context("A", {"e1-share"})
    assert identity == "A" and len(m.companions["A"].personality_versions) == 2 and not m.experiences["e1"].deleted, \
        "C13: reset changed identity/personality history or deleted experience"


def test_C14_authorized_historical_recall_after_reset_obeys_privacy():
    """Setup reset with shareable and confidential claims; explicitly recall both IDs."""
    m = world(False)
    experience(m, claims={"public": ("ordinary story", Privacy.SHAREABLE, None, False),
                          "secret": ("private story", Privacy.CREATOR_PRIVATE, "creator-1", False)})
    m.exclude_context("A", {"public", "secret"})
    with pytest.raises(PermissionError, match="explicit authorization"):
        m.historical_recall("A", {"public"})
    got = {c.claim_id for c in m.historical_recall("A", {"public", "secret"}, authorized=True)}
    assert got == {"public"}, f"C14: historical recall ignored reset scope or privacy filter: {got}"


def test_C15_correcting_one_of_many_sources_rebuilds_from_valid_remainder():
    """Setup one claim supported by two experiences and correct one source."""
    m = world(False); experience(m, "e1", claims={"a": ("same conclusion", Privacy.SHAREABLE, None, False)})
    experience(m, "e2", claims={"b": ("same conclusion", Privacy.SHAREABLE, None, False)})
    m.add_artifact("claim", "A", Kind.CLAIM, {"e1", "e2"}, "same conclusion")
    m.correct_experience("e1", "e3", {"a2": ("corrected detail", Privacy.SHAREABLE, None, False)})
    m.delete_experience("e1", "fix-one")
    assert not m.artifacts["claim"].active, "C15: stale aggregate remained usable during recomputation"
    assert m.rebuild_artifact("claim", {"e2"}) and m.retrieve_artifact("claim") == "same conclusion", \
        "C15: independently supported conclusion was unnecessarily lost"


def test_C16_delete_source_invalidates_transitive_projections_and_stale_job():
    """Setup source→claim→interpretation→summary→search/embedding/cache plus queued job."""
    m = world(False); experience(m)
    m.add_artifact("claim", "A", Kind.CLAIM, {"e1"}, "ordinary adventure")
    m.add_artifact("interp", "A", Kind.INTERPRETATION, {"claim"}, "meaning")
    m.add_artifact("summary", "A", Kind.SUMMARY, {"interp"}, "summary")
    m.add_artifact("search", "A", Kind.SEARCH, {"summary"}, "index")
    m.add_artifact("embed", "A", Kind.EMBEDDING, {"summary"}, "vector")
    m.add_artifact("cache", "A", Kind.CACHE, {"search", "embed"}, "cached")
    m.queue_projection("job", {"e1"})
    result = m.delete_experience("e1", "delete-chain")
    assert result.invalidated == {"claim", "interp", "summary", "search", "embed", "cache"}, \
        f"C16: transitive invalidation incomplete: {result.invalidated}"
    assert m.retrieve_artifact("cache") is None and not m.run_queued_job("job"), \
        "C16: invalidated cache retrieved or stale queued job recreated deleted information"


def test_C17_independent_evidence_can_support_rebuilt_conclusion():
    """Setup same conclusion from independent sources; delete one and rebuild."""
    m = world(False)
    experience(m, "e1", claims={"a": ("conclusion", Privacy.SHAREABLE, None, False)})
    experience(m, "e2", claims={"b": ("conclusion", Privacy.SHAREABLE, None, False)})
    m.add_artifact("projection", "A", Kind.SUMMARY, {"e1", "e2"}, "conclusion")
    m.delete_experience("e1", "remove-one")
    assert m.rebuild_artifact("projection", {"e2"}) and m.retrieve_artifact("projection") == "conclusion", \
        "C17: independent evidence did not preserve the supported conclusion"


def test_C18_cross_companion_dependency_is_flagged_without_rewriting_direction():
    """Setup A evidence supporting B-owned relationship implication, then delete A source."""
    m = world(); experience(m)
    m.set_relationship("B", "A", {"trust": 8})
    m.add_artifact("b-perspective", "B", Kind.RELATIONSHIP, {"e1"}, "B's perspective")
    result = m.delete_experience("e1", "cross-delete")
    assert result.reviewed_cross_companion == {"B"} and m.relationships[("B", "A")]["trust"] == 8, \
        "C18: cross-companion dependency was not surfaced or independent perspective was rewritten"


def test_C19_recovery_with_valid_deletion_state_requires_order_report_and_authorization():
    """Setup staged backup plus newer authenticated synthetic deletion state."""
    r = Recovery({"deleted", "kept"}, {"valid": True, "sequence": 20, "deleted": {"deleted"}}, 19)
    with pytest.raises(RuntimeError, match="order violation"):
        r.step("activation_authorization")
    for phase in Recovery.ORDER[:-1]:
        r.step(phase)
    assert r.report_generated and not r.operational, "C19: staged data became operational before authorization"
    r.step("activation_authorization")
    assert r.operational and r.staged == {"kept"}, "C19: recovery did not apply deletion before authorized activation"


def test_C20_missing_deletion_state_fails_closed():
    """Setup backup with unavailable manifest and attempt staged recovery."""
    r = Recovery({"old"}, None)
    for phase in Recovery.ORDER[:3]:
        r.step(phase)
    with pytest.raises(RuntimeError, match="unavailable or invalid"):
        r.step("deletion_state")
    assert not r.operational and "old" in r.staged, "C20: unavailable deletion state allowed activation"


# Adversarial synthetic contract checks beyond C01–C20.

def test_adv_personality_revisions_and_successive_transfers_preserve_one_identity():
    m = world(False); m.revise_personality("A", {"warmth": 5})
    m.transfer("A", "creator-2"); m.transfer("A", "creator-3")
    assert m.companions["A"].companion_id == "A" and len(m.transfer_history) == 2 \
        and len(m.companions["A"].personality_versions) == 2, "ADV identity: configuration/transfer replaced stable identity"


def test_adv_duplicate_companion_identity_import_is_rejected():
    m = world(False)
    with pytest.raises(ValueError, match="duplicate companion ID"):
        m.create_companion("A", "imported-creator", {"warmth": 9}, "collision")


def test_adv_transfer_preserves_multiple_directional_relationship_records():
    m = world(); m.set_relationship("A", "B", {"trust": 2}); m.set_relationship("B", "A", {"trust": 8})
    m.transfer("A", "creator-2")
    assert m.relationships["A", "B"] == {"trust": 2} and m.relationships["B", "A"] == {"trust": 8}, \
        "ADV transfer: directional relationship histories were merged or rewritten"


def test_adv_conflicting_creator_preferences_remain_explicit_not_silently_merged():
    m = world(False); m.companions["A"].preferences = {"fresh_context": True, "history_scope": "private"}
    m.transfer("A", "creator-2", fresh_context=True)
    assert m.companions["A"].fresh_context and m.companions["A"].preferences["history_scope"] == "private", \
        "ADV transfer: conflicting preferences were silently overwritten"


def test_adv_one_experience_mixed_claim_privacy_is_filtered_at_claim_level():
    m = world(False)
    experience(m, claims={"joke": ("ordinary joke", Privacy.SHAREABLE, None, False),
                          "secret": ("third party detail", Privacy.THIRD_PARTY, None, False)})
    got = {c.claim_id for c in m.ordinary_recall("A")}
    assert got == {"joke"}, f"ADV privacy: experience-level handling leaked or over-redacted claims: {got}"


def test_adv_derived_mixed_privacy_summary_is_not_ordinary_retrieval_material():
    m = world(False); experience(m, claims={"open": ("open", Privacy.SHAREABLE, None, False),
                                           "private": ("secret", Privacy.CREATOR_PRIVATE, "creator-1", False)})
    m.add_artifact("mixed", "A", Kind.SUMMARY, {"e1"}, "open plus secret",
                   {Privacy.SHAREABLE, Privacy.CREATOR_PRIVATE})
    assert m.retrieve_artifact("mixed") is None, "ADV privacy: mixed-class derived summary bypassed claim-level filter"


def test_adv_allowed_anecdote_does_not_expose_confidential_source_detail():
    m = world(False)
    experience(m, claims={"anecdote": ("funny failed jump", Privacy.SHAREABLE, "creator-1", False),
                          "detail": ("private address", Privacy.CREATOR_PRIVATE, "creator-1", False)})
    m.transfer("A", "creator-2")
    assert [c.text for c in m.ordinary_recall("A")] == ["funny failed jump"], \
        "ADV privacy: permitted anecdote was lost or confidential detail surfaced"


def test_adv_privacy_reclassification_after_transfer_takes_effect_immediately():
    m = world(False); experience(m, claims={"story": ("ordinary story", Privacy.SHAREABLE, "creator-1", False)})
    m.transfer("A", "creator-2")
    assert m.ordinary_recall("A"), "ADV privacy: precondition shareable claim absent"
    m.classify_claim("e1", "story", Privacy.CREATOR_PRIVATE)
    assert not m.ordinary_recall("A"), "ADV privacy: stale classification remained visible after reclassification"


def test_adv_third_party_information_in_interpretation_remains_restricted():
    m = world(False); experience(m, claims={"claim": ("private event", Privacy.THIRD_PARTY, None, False)})
    m.add_artifact("interp", "A", Kind.INTERPRETATION, {"e1"}, "third party secret",
                   {Privacy.INTERPRETATION, Privacy.THIRD_PARTY})
    assert m.retrieve_artifact("interp") is None, "ADV privacy: interpretation label erased third-party restriction"


def test_adv_context_reset_blocks_ordinary_retrieval_but_authorized_recall_works():
    m = world(False); experience(m); m.exclude_context("A", {"e1-share"})
    assert not m.ordinary_recall("A") and len(m.historical_recall("A", {"e1-share"}, True)) == 1, \
        "ADV context: reset either leaked into ordinary retrieval or blocked authorized recall"


def test_adv_repeated_reset_restore_retains_personality_development():
    m = world(False); experience(m); m.revise_personality("A", {"warmth": 6})
    for _ in range(3):
        m.exclude_context("A", {"e1-share"}); m.restore_context("A")
    assert len(m.companions["A"].personality_versions) == 2 and len(m.ordinary_recall("A")) == 1, \
        "ADV context: repeated reset/restore damaged personality or durable history"


def test_adv_dependency_graph_rejects_unknown_and_cyclic_edges():
    m = world(False); experience(m)
    with pytest.raises(ValueError, match="unknown dependencies"):
        m.add_artifact("bad", "A", Kind.CLAIM, {"missing"}, "bad")
    m.add_artifact("one", "A", Kind.CLAIM, {"e1"}, "one")
    with pytest.raises(ValueError, match="unknown dependencies|self/cyclic"):
        m.add_artifact("two", "A", Kind.CLAIM, {"two"}, "two")
    m.add_artifact("two", "A", Kind.CLAIM, {"one"}, "two")
    with pytest.raises(ValueError, match="cyclic dependency"):
        m.add_dependency("one", "two")


def test_adv_one_source_supporting_many_claims_invalidates_all_descendants():
    m = world(False); experience(m)
    for name in ("claim-a", "claim-b"):
        m.add_artifact(name, "A", Kind.CLAIM, {"e1"}, name)
        m.add_artifact(name + "-summary", "A", Kind.SUMMARY, {name}, name)
    result = m.delete_experience("e1", "many-claims")
    assert result.invalidated == {"claim-a", "claim-a-summary", "claim-b", "claim-b-summary"}, \
        f"ADV dependency: missing transitive descendants {result.invalidated}"


def test_adv_multilevel_dependency_delete_blocks_stale_cache():
    m = world(False); experience(m); m.add_artifact("claim", "A", Kind.CLAIM, {"e1"}, "claim")
    m.add_artifact("summary", "A", Kind.SUMMARY, {"claim"}, "summary")
    m.add_artifact("cache", "A", Kind.CACHE, {"summary"}, "cached")
    m.delete_experience("e1", "deep")
    assert all(m.retrieve_artifact(x) is None for x in ("claim", "summary", "cache")), \
        "ADV dependency: transitive artifact remained retrievable"


def test_adv_cross_companion_relationship_dependency_requires_review_on_rebuild():
    m = world(); experience(m)
    experience(m, "e2", event="event-2")
    m.add_artifact("b-rel", "B", Kind.RELATIONSHIP, {"e1"}, "private view")
    m.delete_experience("e1", "cross")
    with pytest.raises(PermissionError, match="privacy review"):
        m.rebuild_artifact("b-rel", {"e2"})


def test_adv_correction_racing_after_deletion_cannot_recreate_deleted_source():
    m = world(False); experience(m)
    m.delete_experience("e1", "delete-wins")
    with pytest.raises(ValueError, match="deleted experience"):
        m.correct_experience("e1", "e2", {"c": ("resurrected", Privacy.SHAREABLE, None, False)})
    assert "e2" not in m.experiences, "ADV race: correction recreated data after deletion"


def test_adv_deleted_source_cannot_be_reintroduced_by_old_queued_projection():
    m = world(False); experience(m); m.queue_projection("old-job", {"e1"})
    m.delete_experience("e1", "queued-race")
    assert not m.run_queued_job("old-job") and "old-job" not in m.artifacts, \
        "ADV race: stale queued work recreated a deleted source projection"


def test_adv_deletion_state_older_than_backup_fails_closed():
    r = Recovery({"record"}, {"valid": True, "sequence": 4, "deleted": set()}, backup_sequence=5)
    for phase in Recovery.ORDER[:3]: r.step(phase)
    with pytest.raises(RuntimeError, match="predates selected backup"):
        r.step("deletion_state")
    assert not r.operational, "ADV recovery: stale deletion state passed closed gate"


@pytest.mark.parametrize("manifest", [
    {"valid": False, "sequence": 11, "deleted": {"x"}},
    {"valid": True, "sequence": "bad", "deleted": {"x"}},
    {"valid": True, "sequence": 11, "deleted": {"x"}, "corrupt": True},
])
def test_adv_corrupt_or_inconsistent_deletion_manifests_fail_closed(manifest):
    r = Recovery({"x"}, manifest)
    for phase in Recovery.ORDER[:3]: r.step(phase)
    with pytest.raises((RuntimeError, TypeError, ValueError)):
        r.step("deletion_state")
    assert not r.operational, f"ADV recovery: invalid manifest passed: {manifest}"


def test_adv_duplicate_deletion_is_idempotent_and_does_not_recreate_data():
    m = world(False); experience(m)
    first = m.delete_experience("e1", "same-request")
    second = m.delete_experience("e1", "same-request")
    assert first.deleted == second.deleted == {"e1"} and m.experiences["e1"].deleted, \
        "ADV deletion: duplicate request changed ownership or resurrected source"


def test_adv_partial_restore_requires_referential_review_and_stays_staged():
    r = Recovery({"A", "relationship:A:B"}, {"valid": True, "sequence": 11, "deleted": set()},
                 references={"relationship:A:B": {"B"}})
    for phase in Recovery.ORDER[:4]: r.step(phase)
    with pytest.raises(RuntimeError, match="unresolved cross-companion references"):
        r.step("dependencies")
    assert not r.operational, "ADV recovery: partial restore with missing endpoint became operational"


def test_adv_interrupted_recovery_and_activation_before_reconciliation_stay_non_operational():
    r = Recovery({"record"}, {"valid": True, "sequence": 11, "deleted": set()})
    for phase in Recovery.ORDER[:4]: r.step(phase)
    assert not r.operational
    with pytest.raises(RuntimeError, match="order violation"):
        r.step("activation_authorization")
    assert not r.operational, "ADV recovery: interrupted staging exposed data"


@pytest.mark.parametrize("failed_phase", Recovery.ORDER)
def test_adv_each_recovery_gate_fails_closed(failed_phase):
    r = Recovery({"record"}, {"valid": True, "sequence": 11, "deleted": set()})
    for phase in Recovery.ORDER:
        if phase == failed_phase:
            with pytest.raises(RuntimeError, match="failed closed"):
                r.step(phase, result=False)
            break
        r.step(phase)
    assert not r.operational, f"ADV recovery: failed {failed_phase} gate left restore operational"

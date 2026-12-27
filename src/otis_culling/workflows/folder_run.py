"""Single-folder policy and result preparation. No UI or catalog writes."""
from dataclasses import replace

from ..otis_profiles import enable_raw_quality_revision


def prepare_settings(run_settings, preferences, *, configure, studio, fresh, resume_cached):
    """Apply the selected profile before computing learning and measurement settings."""
    run_settings = replace(run_settings, learn_preferences=preferences.learn_preferences,
                           destination_root=preferences.destination_root)
    run_settings = configure(run_settings)
    if fresh:
        run_settings = replace(run_settings, learn_preferences=False, studio_pitch_deg=None)
    run_settings = studio(run_settings)
    if not resume_cached:
        run_settings = enable_raw_quality_revision(run_settings)
    return run_settings


def restore_choices(results, *, choice, lookup):
    """The caller supplies its scoped ledger and any live records for this run."""
    for item in results:
        existing = lookup(item.asset.asset_id)
        if not item.thumbnail_png and existing is not None:
            item.thumbnail_png = existing.thumbnail_png
        saved = choice(item)
        if saved is not None:
            item.decision.set_manual(saved, restored=(
                existing is None or existing.decision.override is not saved or existing.decision.restored_override
            ))
        if existing is not None and saved == existing.decision.override:
            item.decision.revision = max(item.decision.revision, existing.decision.revision)


def mark_fresh_results(results, fresh_token):
    if fresh_token:
        for item in results:
            item.quality_evidence["fresh_cache_token_v9"] = fresh_token


def finalize_results(results, run_settings):
    """Reconcile after manual choices and before the caller persists a run."""
    from ..culling.scenes import resolve_manual_choices
    from ..culling.merge_review import stage_review_plans

    locked = {r.asset.asset_id for r in results if r.decision.override is not None}
    updated, _ = stage_review_plans(results, [], locked, run_settings)
    if updated:
        by_id = {r.asset.asset_id: r for r in updated}
        results = [by_id.get(r.asset.asset_id, r) for r in results]
    resolve_manual_choices(results)
    if any(r.quality_evidence.get("delivery_v9", {}).get("selector_version") in (2, 3, 4) for r in results):
        from ..culling.delivery_context import reconcile_delivery
        reconcile_delivery(results)
    return results

"""Persist an editor draft without applying it to the open album."""
from dataclasses import replace

from ..otis_profiles import FACTORY, mode_key
from ..storage.transactions import atomic_write


def write_profile(store, original, draft, name, *, default, new=False,
                  preferences=None, saved_learning=None, learn_preferences=None):
    with atomic_write(store.db):
        if draft["id"] == FACTORY and not new:
            identifier = (store.save_factory_delivery(draft, expected=original)
                          if draft != original else FACTORY)
        else:
            identifier = store.save(draft, name, copy=new)
        if default:
            store.set_default(identifier, mode_key(draft))
        if learn_preferences is not None:
            prior = preferences.load_settings()
            if prior.learn_preferences != saved_learning:
                raise ValueError("Tùy chọn học gu đã thay đổi. Hãy mở lại.")
            if not preferences.save_settings(replace(prior, learn_preferences=learn_preferences)):
                raise OSError("Không thể lưu tùy chọn học gu.")
    return identifier

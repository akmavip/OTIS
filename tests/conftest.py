"""Shared test isolation.

A source checkout ships the runtime models in ``<repo>/models``. Tests must not
pick those files up by accident, so by default every test sees an empty models
folder. Tests that exercise real model files set ``OTIS_CULLING_MODELS``
themselves (or remove this override explicitly).
"""
import pytest


@pytest.fixture(autouse=True)
def _isolated_models_folder(tmp_path_factory, monkeypatch):
    monkeypatch.setenv("OTIS_CULLING_MODELS", str(tmp_path_factory.mktemp("no-models")))

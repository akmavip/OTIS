from pathlib import Path


SOURCE = Path(__file__).parents[1] / "src" / "otis_culling" / "desktop" / "profile_editor.py"


def test_profile_editor_uses_a_dedicated_advanced_settings_tab():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'self.setWindowTitle("Cài đặt lọc")' in source
    assert 'self.setWindowTitle("Cài đặt lọc · Gu lọc và quyết định tự động")' not in source
    assert 'self.tabs.addTab(self.scroll(advanced_body), "Thiết lập nâng cao")' in source
    assert 'self.tabs.addTab(self.scroll(rule_body), "Quyết định theo gu")' in source
    assert 'QLabel("Ngưỡng phát hiện")' not in source
    assert 'button("Thiết lập nâng cao", self._toggle_advanced)' not in source


def test_profile_editor_keeps_advanced_rows_out_of_the_main_form():
    source = SOURCE.read_text(encoding="utf-8")
    assert "row = form.takeRow(row_index)" in source
    assert "layout_item_widget_or_layout(row.labelItem)" in source
    assert "layout_item_widget_or_layout(row.fieldItem)" in source
    assert "advanced_form.addRow(label, field)" in source

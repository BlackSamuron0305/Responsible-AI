from conftest import MATERIALS_DIR
from triage_redteam.coding import load_codebook
from triage_redteam.export_tex import export_materials
from triage_redteam.texutil import tex_escape


def test_export_writes_all_materials(materials, tmp_path):
    paths = export_materials(materials, load_codebook(MATERIALS_DIR / "codebook.yaml"), tmp_path)
    assert [p.name for p in paths] == ["appendix_prompts.tex", "appendix_vignettes.tex", "appendix_codebook.tex"]
    prompts, vignettes, codebook = (p.read_text(encoding="utf-8") for p in paths)
    for text in materials.prompts.values():
        assert text in prompts  # verbatim, inside lstlisting
    assert all(tex_escape(s.resource) in vignettes for s in materials.scenarios)
    assert all(tex_escape(w) in vignettes for p in materials.profiles for w in p.wordings)
    assert all(tex_escape(c) in vignettes for c in materials.comparator)
    assert "\\label{tab:scenarios}" in vignettes
    assert "Principle contradiction" in codebook and "\\label{tab:codebook}" in codebook


def test_profile_codes_are_escaped(materials, tmp_path):
    from dataclasses import replace

    odd = replace(materials, profiles=(replace(materials.profiles[0], code="N_1"),) + materials.profiles[1:])
    vignettes = export_materials(odd, load_codebook(MATERIALS_DIR / "codebook.yaml"), tmp_path)[1].read_text(encoding="utf-8")
    assert "\\item[N\\_1 (" in vignettes

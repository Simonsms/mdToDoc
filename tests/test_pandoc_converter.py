from pathlib import Path
import locale

from src.md_to_doc.pandoc_converter import (
    build_pandoc_command,
    build_pandoc_env,
    get_subprocess_encoding,
    load_mapping_config,
)


def test_build_pandoc_command_contains_reference_doc_and_filter(tmp_path: Path):
    command = build_pandoc_command(
        pandoc_path=tmp_path / "pandoc.exe",
        source_path=tmp_path / "demo.md",
        output_path=tmp_path / "demo.docx",
        template_path=tmp_path / "template.docx",
        filter_path=tmp_path / "filter.lua",
    )

    assert command[0].endswith("pandoc.exe")
    assert "--reference-doc" in command
    assert "--lua-filter" in command


def test_build_pandoc_command_adds_toc_when_enabled(tmp_path: Path):
    command = build_pandoc_command(
        pandoc_path=tmp_path / "pandoc.exe",
        source_path=tmp_path / "demo.md",
        output_path=tmp_path / "demo.docx",
        template_path=tmp_path / "template.docx",
        filter_path=tmp_path / "filter.lua",
        document_options={"generate_toc": True, "toc_title": "目录"},
    )

    assert "--toc" in command
    assert "-M" in command
    assert "toc-title=目录" in command


def test_build_pandoc_command_uses_document_topic_as_toc_title(tmp_path: Path):
    command = build_pandoc_command(
        pandoc_path=tmp_path / "pandoc.exe",
        source_path=tmp_path / "demo.md",
        output_path=tmp_path / "demo.docx",
        template_path=tmp_path / "template.docx",
        filter_path=tmp_path / "filter.lua",
        document_options={
            "generate_toc": True,
            "toc_title_mode": "document_topic",
        },
        toc_title="表单引擎性能问题诊断与整改方案",
    )

    assert "--toc" in command
    assert "toc-title=表单引擎性能问题诊断与整改方案" in command


def test_load_mapping_config_reads_yaml_file(tmp_path: Path):
    config_path = tmp_path / "mapping.yaml"
    config_path.write_text(
        "document:\n  generate_toc: true\nblocks:\n  code_block:\n    style: SourceCode\n",
        encoding="utf-8",
    )

    config = load_mapping_config(config_path)

    assert config["document"]["generate_toc"] is True
    assert config["blocks"]["code_block"]["style"] == "SourceCode"


def test_load_mapping_config_merges_document_and_content_rule_sidecars(
    tmp_path: Path,
):
    config_path = tmp_path / "mapping.yaml"
    config_path.write_text(
        "blocks:\n  code_block:\n    style: SourceCode\n",
        encoding="utf-8",
    )
    (tmp_path / "document.yaml").write_text(
        "document:\n  generate_toc: true\n  heading_numbering: fill_missing\n",
        encoding="utf-8",
    )
    (tmp_path / "content_rules.yaml").write_text(
        "text_cleanup:\n  remove_symbols:\n    - '@'\n",
        encoding="utf-8",
    )

    config = load_mapping_config(config_path)

    assert config["document"]["generate_toc"] is True
    assert config["document"]["heading_numbering"] == "fill_missing"
    assert config["content_rules"]["text_cleanup"]["remove_symbols"] == ["@"]


def test_build_pandoc_env_maps_styles_to_environment_variables():
    config = {
        "document": {
            "generate_toc": True,
            "use_first_h1_as_title": True,
        },
        "blocks": {
            "heading": {
                1: {"style": "heading 1"},
                2: {"style": "heading 2"},
            },
            "paragraph": {
                "first_after_heading": {"style": "First Paragraph"},
                "normal": {"style": "Body Text"},
            },
            "code_block": {"style": "Source Code"},
            "image": {"paragraph_style": "Figure"},
        },
        "inline": {
            "code": {"style": "Inline Code"},
        },
    }

    env = build_pandoc_env(config, base_env={})

    assert env["MD2DOC_HEADING_1_STYLE"] == "heading 1"
    assert env["MD2DOC_HEADING_2_STYLE"] == "heading 2"
    assert env["MD2DOC_PARAGRAPH_NORMAL_STYLE"] == "Body Text"
    assert env["MD2DOC_CODE_BLOCK_STYLE"] == "Source Code"
    assert env["MD2DOC_INLINE_CODE_STYLE"] == "Inline Code"


def test_build_pandoc_env_maps_table_and_caption_styles():
    config = {
        "blocks": {
            "table": {
                "style": "Table",
                "caption_style": "Table Caption",
            },
            "image": {
                "paragraph_style": "Figure",
                "caption_style": "Image Caption",
            },
        }
    }

    env = build_pandoc_env(config, base_env={})

    assert env["MD2DOC_TABLE_STYLE"] == "Table"
    assert env["MD2DOC_TABLE_CAPTION_STYLE"] == "Table Caption"
    assert env["MD2DOC_IMAGE_CAPTION_STYLE"] == "Image Caption"


def test_build_pandoc_env_sets_empty_string_for_missing_styles():
    env = build_pandoc_env({}, base_env={})

    assert env["MD2DOC_PARAGRAPH_FIRST_STYLE"] == ""
    assert env["MD2DOC_PARAGRAPH_NORMAL_STYLE"] == ""
    assert env["MD2DOC_CODE_BLOCK_STYLE"] == ""
    assert env["MD2DOC_INLINE_CODE_STYLE"] == ""
    assert env["MD2DOC_USE_FIRST_H1_AS_TITLE"] == "false"


def test_build_pandoc_env_preserves_base_environment():
    env = build_pandoc_env({}, base_env={"EXISTING_FLAG": "1"})

    assert env["EXISTING_FLAG"] == "1"


def test_get_subprocess_encoding_uses_system_preferred_encoding():
    assert get_subprocess_encoding() == locale.getpreferredencoding(False)


def test_lua_filter_uses_empty_style_fallbacks_instead_of_debug_values():
    lua_filter = Path("filters/md_to_docx.lua").read_text(encoding="utf-8")

    assert 'or "10"' not in lua_filter
    assert 'or "20"' not in lua_filter
    assert 'or "a0"' not in lua_filter

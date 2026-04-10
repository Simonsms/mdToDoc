from src.md_to_doc.gui.models import ConversionRequest


def test_conversion_request_keeps_mode_and_paths():
    request = ConversionRequest(
        mode="single_file",
        source_path="E:/docs/demo.md",
        template_path="E:/tpl/template.docx",
        output_path="E:/out",
        config_path="E:/config/mapping.yaml",
        recursive=False,
        keep_intermediate=False,
        disable_word_postprocess=False,
    )
    assert request.mode == "single_file"
    assert request.source_path.endswith("demo.md")


def test_conversion_request_allows_missing_config_path():
    request = ConversionRequest(
        mode="single_file",
        source_path="E:/docs/demo.md",
        template_path="E:/tpl/template.docx",
        output_path="E:/out",
        recursive=False,
        keep_intermediate=False,
        disable_word_postprocess=False,
    )
    assert request.config_path is None

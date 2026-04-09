local heading_styles = {
  [1] = os.getenv("MD2DOC_HEADING_1_STYLE") or "10",
  [2] = os.getenv("MD2DOC_HEADING_2_STYLE") or "20",
  [3] = os.getenv("MD2DOC_HEADING_3_STYLE") or "3",
  [4] = os.getenv("MD2DOC_HEADING_4_STYLE") or "4",
  [5] = os.getenv("MD2DOC_HEADING_5_STYLE") or "5",
  [6] = os.getenv("MD2DOC_HEADING_6_STYLE") or "6",
}

local paragraph_first_style = os.getenv("MD2DOC_PARAGRAPH_FIRST_STYLE") or "FirstParagraph"
local paragraph_normal_style = os.getenv("MD2DOC_PARAGRAPH_NORMAL_STYLE") or "a0"
local code_block_style = os.getenv("MD2DOC_CODE_BLOCK_STYLE") or "SourceCode"
local inline_code_style = os.getenv("MD2DOC_INLINE_CODE_STYLE") or "InlineCode"
local image_paragraph_style = os.getenv("MD2DOC_IMAGE_PARAGRAPH_STYLE") or "Figure"
local image_caption_style = os.getenv("MD2DOC_IMAGE_CAPTION_STYLE") or "Image Caption"
local table_style = os.getenv("MD2DOC_TABLE_STYLE") or "Table"
local table_caption_style = os.getenv("MD2DOC_TABLE_CAPTION_STYLE") or "Table Caption"

local function with_custom_style(attr, style_name)
  if style_name == nil or style_name == "" then
    return attr
  end

  attr.attributes["custom-style"] = style_name
  return attr
end

local function is_image_paragraph(block)
  if block.t ~= "Para" and block.t ~= "Plain" then
    return false
  end

  if #block.content ~= 1 then
    return false
  end

  return block.content[1].t == "Image"
end

function Code(el)
  return pandoc.Span(
    { pandoc.Str(el.text) },
    pandoc.Attr("", {}, { ["custom-style"] = inline_code_style })
  )
end

function Image(el)
  if el.caption and #el.caption > 0 then
    el.caption = pandoc.Span(
      el.caption,
      pandoc.Attr("", {}, { ["custom-style"] = image_caption_style })
    )
  end
  return el
end

function Table(el)
  el.attr = with_custom_style(el.attr, table_style)
  if el.caption and el.caption.long and #el.caption.long > 0 then
    el.caption.long = {
      pandoc.Plain(
        pandoc.Span(
          el.caption.long[1].content or el.caption.long[1],
          pandoc.Attr("", {}, { ["custom-style"] = table_caption_style })
        )
      )
    }
  end
  return el
end

function Pandoc(doc)
  local after_header = false
  local transformed = {}

  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" then
      block.attr = with_custom_style(block.attr, heading_styles[block.level] or "")
      after_header = true
      table.insert(transformed, block)
    elseif block.t == "CodeBlock" then
      block.attr = with_custom_style(block.attr, code_block_style)
      after_header = false
      table.insert(transformed, block)
    elseif block.t == "Para" or block.t == "Plain" then
      local style_name = paragraph_normal_style
      if is_image_paragraph(block) then
        style_name = image_paragraph_style
      elseif after_header then
        style_name = paragraph_first_style
      end

      local content = block.content
      local para = pandoc.Para(content)
      local styled = pandoc.Div(
        { para },
        with_custom_style(pandoc.Attr(), style_name)
      )
      after_header = false
      table.insert(transformed, styled)
    else
      after_header = false
      table.insert(transformed, block)
    end
  end

  return pandoc.Pandoc(transformed, doc.meta)
end

---
name: vietcodex-media-ocr
description: Use when extracting burned-in video subtitles (.srt), transcribing audio, separating vocal/instrumental stems, extracting tables from scanned or digital PDFs into JSON/Markdown/XLSX, or generating scannable artistic QR codes via VietCodex MCP tools.
---

# VietCodex Media & OCR MCP Skill

Endpoint: `https://api.vietcodex.com/mcp` (Streamable HTTP)  
Pricing & API Keys: https://api.vietcodex.com/docs#pricing (`1 credit = $0.001 USD`)

## Recommended Agent Workflow

1. **Probe cost before running paid jobs (free, no auth required):**
   Call `estimate_job_cost(tool_name, units)` to check exact credit and USD cost before spending user credits.
2. **Pass public HTTPS URLs only:**
   All paid media/document tools require publicly reachable URLs (private/loopback/LAN URLs are blocked by SSRF protection).
   - Video max: `150 MB` (`<= 20 min`)
   - Audio max: `50 MB` (`<= 60 min`)
   - PDF max: `30 MB` (`<= 10 pages`)
   - Image max: `15 MB`
3. **Handle missing key or low balance gracefully:**
   Paid tools require `Authorization: Bearer vc_live_...`. If a call returns `isError: true` with `AUTH_ERROR` or `INSUFFICIENT_CREDITS`, direct the user to `https://api.vietcodex.com/docs#pricing` to obtain an API key or top up credits.
4. **Download signed artifacts promptly:**
   Tools returning file outputs (`separate_audio_stems` -> `stems_urls`, `extract_pdf_tables` -> `xlsx_url`, `generate_qr_art` -> `image_url`) issue HMAC-signed URLs valid for 60 minutes.

## Tool Reference (6 MCP Tools)

| Tool | Auth | Pricing | Parameters & Output |
| :--- | :--- | :--- | :--- |
| `estimate_job_cost` | Free | 0 credits | `tool_name` (`extract_video_hardsub_srt`, `transcribe_audio`, `separate_audio_stems`, `extract_pdf_tables`, `generate_qr_art`, `compress_pdf`, `pixelate_image`), `units` (float, default `1.0`). Returns `{tool_name, unit, units_billed, credits, usd_cost, apify_usd_cost}`. |
| `extract_video_hardsub_srt` | Bearer | 40 credits/min | `video_url` (str), `language` (`"auto"`, `"zh"`, `"vi"`, `"en"`). Extracts burned-in hardsubs + speech into `{job_id, srt, num_segments, duration_sec, language, credits_charged}`. |
| `transcribe_audio` | Bearer | 15 credits/min | `audio_url` (str), `language` (`"auto"`), `output_format` (`"srt"`, `"vtt"`, `"text"`, `"json"`). Returns `{job_id, text, srt, vtt, duration_sec, language, credits_charged}`. |
| `separate_audio_stems` | Bearer | 30 credits/min | `audio_url` (str), `stems` (`"2stems"` or `"4stems"`). Runs Demucs and returns `{job_id, stems_urls, duration_sec, credits_charged}`. |
| `extract_pdf_tables` | Bearer | 5 credits/page | `pdf_url` (str), `borderless` (bool, default `false`). OCRs tables into `{job_id, pages, tables_json, tables_markdown, xlsx_url, credits_charged}`. |
| `generate_qr_art` | Bearer | 20 credits/image | `url_content` (str), `prompt` (str). Generates scannable artistic QR PNG and returns `{job_id, image_url, credits_charged}`. |

## Notes

- Failed or timed-out jobs automatically refund 100% of reserved credits.
- If a long video or audio job exceeds the 55s MCP wait window, `WAIT_TIMEOUT` returns `job_id` and `poll_url` (`GET https://api.vietcodex.com/v1/jobs/{job_id}`).

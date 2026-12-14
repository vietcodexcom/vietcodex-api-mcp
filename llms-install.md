# Agent Auto-Install Instructions: VietCodex MCP (`https://api.vietcodex.com/mcp`)

Use this guide when an AI coding agent (Cline, Claude Code, Cursor, VS Code Copilot, or Gemini CLI) is asked to install and verify the **VietCodex** remote Streamable HTTP MCP server.

## 1. Server Connection Details

- **Server Name:** `vietcodex`
- **Transport:** Streamable HTTP (`http` / `streamable-http`)
- **Endpoint URL:** `https://api.vietcodex.com/mcp`
- **Authentication Header:** `Authorization: Bearer ${VIETCODEX_API_KEY}` (`vc_live_...`)
- **Pricing & API Keys:** `https://api.vietcodex.com/docs#pricing` (`1 credit = $0.001 USD`)

> **No local binary or Docker build required.** All heavy OCR, transcription, Demucs stem separation, and GPU workloads run remotely at `https://api.vietcodex.com/mcp`.

## 2. Client-Specific Installation

### Cline / Claude Desktop / Cursor (`mcpServers` JSON)
Add the following entry to your MCP settings file (`.cursor/mcp.json`, `~/.cursor/mcp.json`, or Cline MCP config):

```json
{
  "mcpServers": {
    "vietcodex": {
      "type": "http",
      "url": "https://api.vietcodex.com/mcp",
      "headers": {
        "Authorization": "Bearer ${env:VIETCODEX_API_KEY}"
      }
    }
  }
}
```

### Claude Code CLI
```bash
claude mcp add --transport http vietcodex https://api.vietcodex.com/mcp \
  --header "Authorization: Bearer ${VIETCODEX_API_KEY}"
```

### VS Code (`mcp.json`)
```json
{
  "servers": {
    "vietcodex": {
      "type": "http",
      "url": "https://api.vietcodex.com/mcp",
      "headers": {
        "Authorization": "Bearer ${env:VIETCODEX_API_KEY}"
      }
    }
  }
}
```

### Gemini CLI Extensions
```bash
gemini extensions install https://github.com/vietcodexcom/vietcodex-api-mcp
```
Then export `VIETCODEX_API_KEY="vc_live_..."` in your shell or configure it when prompted by `gemini-extension.json`.

## 3. Free Verification Probe (No API Key Required)

After connecting the MCP server, verify connectivity immediately without spending credits by calling the free `estimate_job_cost` tool:

```json
{
  "name": "estimate_job_cost",
  "arguments": {
    "tool_name": "extract_pdf_tables",
    "units": 4
  }
}
```

Expected response:
- `units_billed`: `4`
- `credits`: `20`
- `usd_cost`: `0.02`

## 4. Obtaining `VIETCODEX_API_KEY` for Paid Tools

Paid tools (`extract_video_hardsub_srt`, `transcribe_audio`, `separate_audio_stems`, `extract_pdf_tables`, `generate_qr_art`) require a valid `VIETCODEX_API_KEY` passed via `Authorization: Bearer vc_live_...`.

- Visit **https://api.vietcodex.com/docs#pricing** to get a key and top up pay-as-you-go credits (`1 credit = $0.001 USD`).
- If `VIETCODEX_API_KEY` is unset or empty, inform the user they can still call `estimate_job_cost` for free and ask them to set `VIETCODEX_API_KEY` from **https://api.vietcodex.com/docs#pricing** before running paid jobs.

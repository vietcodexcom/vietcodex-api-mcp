[VietCodex Unified API & MCP](https://api.vietcodex.com) — Remote Streamable HTTP MCP server (`https://api.vietcodex.com/mcp`) for video hardsub OCR, multilingual speech transcription, Demucs audio stem separation, PDF table extraction, and artistic QR generation.

# VietCodex MCP (`com.vietcodex/api`)

Pay-as-you-go AI media and document processing over **Streamable HTTP MCP** — zero local GPU, zero Docker build, and a free `estimate_job_cost` pricing probe before spending credits (`1 credit = $0.001 USD`).

## 1-Click Install

- **Install in Cursor:** [Add VietCodex MCP to Cursor](cursor://anysphere.cursor-deeplink/mcp/install?name=vietcodex&config=eyJ1cmwiOiJodHRwczovL2FwaS52aWV0Y29kZXguY29tL21jcCJ9)
- **Install in VS Code:** [Add VietCodex MCP to VS Code](vscode:mcp/install?%7B%22name%22%3A%22vietcodex%22%2C%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A%2F%2Fapi.vietcodex.com%2Fmcp%22%7D)
- **VS Code Official Registry:** [Install `com.vietcodex/api`](vscode:mcp/by-name/com.vietcodex/api)
- **AI Agents (Cline / Claude / Gemini):** See [`llms-install.md`](./llms-install.md) and [`skills/vietcodex-media-ocr/SKILL.md`](./skills/vietcodex-media-ocr/SKILL.md).

## Endpoint & Authentication

- **MCP Endpoint (Streamable HTTP):** `https://api.vietcodex.com/mcp`
- **Free Probe:** `tools/list`, `resources/list`, `prompts/list`, and `estimate_job_cost` work without authentication.
- **Paid Tools Auth:** Pass `Authorization: Bearer vc_live_<your_key>` (set `VIETCODEX_API_KEY` in your client env). Get keys & credits at [https://api.vietcodex.com/docs#pricing](https://api.vietcodex.com/docs#pricing).
- **Machine-Readable Docs:** [https://api.vietcodex.com/llms.txt](https://api.vietcodex.com/llms.txt)

## MCP Tools & Pricing (`1 credit = $0.001 USD`)

| Tool | Unit | Credits / Unit | USD / Unit | Description |
| :--- | :--- | ---: | ---: | :--- |
| `estimate_job_cost` | query | 0 (Free) | $0.000 | Free pricing probe (no API key required) returning billed units, credits, USD cost, and Apify comparison cost. |
| `extract_video_hardsub_srt` | minute | 40 | $0.040 | Extract burned-in (hardsub) video subtitles and speech into `.srt` format (Chinese/Vietnamese/English/auto). |
| `transcribe_audio` | minute | 15 | $0.015 | Transcribe public audio URL to plain text, `.srt`, `.vtt`, or JSON segments. |
| `separate_audio_stems` | minute | 30 | $0.030 | Separate audio into `2stems` (vocals/instrumental) or `4stems` via Demucs, returning signed download URLs. |
| `extract_pdf_tables` | page | 5 | $0.005 | OCR/extract tables from scanned or digital PDFs into JSON, Markdown, and a signed `.xlsx` URL. |
| `generate_qr_art` | image | 20 | $0.020 | Generate a scannable artistic QR PNG image from a target URL and creative prompt. |

> Failed or timed-out jobs automatically refund **100%** of reserved credits.

## Manual Client Snippets

### Claude Code
```bash
claude mcp add --transport http vietcodex https://api.vietcodex.com/mcp \
  --header "Authorization: Bearer ${VIETCODEX_API_KEY}"
```

### Cursor / Claude Desktop / Cline (`mcp.json`)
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

### Gemini CLI Extension
```bash
gemini extensions install https://github.com/vietcodexcom/vietcodex-api-mcp
```

## Official MCP Registry Publishing (`com.vietcodex/api`)

### DNS TXT Verification Checklist
1. Generate an Ed25519 key pair for domain verification on `vietcodex.com`.
2. Add a `TXT` record on the apex domain `vietcodex.com` (`@`):
   `v=MCPv1; k=ed25519; p=<ed25519_public_key>`
3. Verify DNS propagation (`dig TXT vietcodex.com +short`).
4. Authenticate and publish from `mcp-registry/`:
   ```bash
   mcp-publisher login dns --domain vietcodex.com --private-key "$MCP_DNS_PRIVATE_KEY"
   mcp-publisher publish
   ```

## License

MIT — see [LICENSE](./LICENSE).

# Figma CLI

Single-file Figma REST API client. 5 commands, zero external dependencies, Python 3.7+.

Works as a standalone CLI tool or as an AI agent skill for **Claude Code**, **Codex**, **Cursor**, and **Gemini**.

## Commands

| Command | Description |
|---------|------------|
| `file_info` | Get file name, pages, last modified |
| `get_node` | Get a specific node tree |
| `export_image` | Export nodes as PNG/SVG/PDF |
| `list_comments` | List all comments on a file |
| `add_comment` | Add a comment (optionally on a node) |

## Quick Start

### 1. Get your Figma token

1. Go to [figma.com/developers](https://www.figma.com/developers) (or Figma app > Settings > Account > Personal access tokens)
2. Click **Create a new personal access token**
3. Copy the token

### 2. Store the token

<details>
<summary><b>macOS (Keychain)</b></summary>

```bash
security add-generic-password -a "$USER" -s "figma-api-token" -w "YOUR_TOKEN"
```

To update later:
```bash
security delete-generic-password -s "figma-api-token"
security add-generic-password -a "$USER" -s "figma-api-token" -w "NEW_TOKEN"
```
</details>

<details>
<summary><b>Windows (Environment Variable)</b></summary>

**PowerShell (permanent):**
```powershell
[System.Environment]::SetEnvironmentVariable("FIGMA_API_TOKEN", "YOUR_TOKEN", "User")
```

**Or via GUI:** Settings > System > About > Advanced system settings > Environment Variables > New (User variable) > Name: `FIGMA_API_TOKEN`, Value: your token.

Restart your terminal after setting.
</details>

<details>
<summary><b>Linux / WSL (Environment Variable)</b></summary>

Add to `~/.bashrc` or `~/.zshrc`:
```bash
export FIGMA_API_TOKEN="YOUR_TOKEN"
```

Then: `source ~/.bashrc`
</details>

### 3. Run

```bash
# Get file info (file key is the part of the URL after /design/)
python3 figma.py file_info '{"file_key":"abc123XYZ"}'

# Export a frame as PNG
python3 figma.py export_image '{"file_key":"abc123XYZ", "node_ids":"1-2", "format":"png", "scale":2}'

# List comments
python3 figma.py list_comments '{"file_key":"abc123XYZ"}'

# Add a comment
python3 figma.py add_comment '{"file_key":"abc123XYZ", "message":"Looks good!", "node_id":"1-2"}'
```

**Tip:** The file key is in the Figma URL: `figma.com/design/FILE_KEY/...`. Node IDs use `-` separator (not `:`).

## Setup as AI Agent Skill

### Claude Code

```bash
mkdir -p ~/.claude/skills/figma/scripts
cp figma.py ~/.claude/skills/figma/scripts/
```

Create `~/.claude/skills/figma/SKILL.md`:
```yaml
---
name: figma
description: Figma design files via REST API. Read files, export frames, add comments.
allowed-tools: Bash(python3 *)
---

# Figma

Design file access via REST API. Token from Keychain.

## Quick Commands

\```bash
python3 ~/.claude/skills/figma/scripts/figma.py file_info '{"file_key":"KEY"}'
python3 ~/.claude/skills/figma/scripts/figma.py export_image '{"file_key":"KEY","node_ids":"ID","format":"png"}'
\```
```

### Codex (OpenAI)

```bash
mkdir -p ~/.agents/skills/figma/scripts
cp figma.py ~/.agents/skills/figma/scripts/
# Copy SKILL.md as above to ~/.agents/skills/figma/
```

### Cursor

```bash
mkdir -p ~/.cursor/skills/figma/scripts
cp figma.py ~/.cursor/skills/figma/scripts/
# Copy SKILL.md as above to ~/.cursor/skills/figma/
```

### Gemini (CLI)

Use directly — Gemini CLI can execute Python scripts:
```bash
gemini "Read the Figma file abc123XYZ and list all pages. Use: python3 figma.py file_info '{\"file_key\":\"abc123XYZ\"}'"
```

## Token Resolution Order

1. **macOS Keychain** — `security find-generic-password -s "figma-api-token" -w`
2. **Environment variable** — `FIGMA_API_TOKEN`

The script checks Keychain first (macOS only), then falls back to environment variable.

## Requirements

- Python 3.7+
- No external packages (uses `urllib` from stdlib)
- Figma Personal Access Token

## License

MIT

# Eyes: the clipping agent

Paste a long video's link and Eyes turns it into the best short clips for YouTube Shorts and Instagram Reels, on your own Mac. It works out the niche itself, finds the moments (or, for DJ sets and concerts, the drops where the crowd goes off), judges them and edits them. You approve every clip; Eyes never posts anything.

## Install on your Mac

Open Terminal and run:

```bash
curl -fsSL https://raw.githubusercontent.com/Rahul447929/clipping-engine/phase3/prompt-library/install.sh | bash
```

It asks before installing anything: Homebrew tools (uv, ffmpeg, Node, Ollama), Eyes itself (into `~/eyes`), a small local model (about 2 GB), an optional YouTube helper, and Claude Code.

**Your own Claude.** At the end, Claude's sign-in page opens in your browser; approve it with your own account. Eyes runs entirely on your Mac and every Claude call it makes uses the account signed in there, on your own Claude plan. Nobody else's account is involved, and nobody else can use yours. The Eyes page shows "Connected to your Claude" once you are signed in.

## Use it

```bash
cd ~/eyes && uv run python -m clipper.app
```

Then open http://localhost:8765, paste a link and press Start. The page is only reachable from your own Mac.

Needs: a Mac with Apple Silicon (M1 or later), 8 GB of memory or more, and a Claude plan that includes Claude Code.

## Rules

- Only paste videos you have the right to clip: your own, a clipping campaign's, or Creative Commons.
- You approve every clip before anyone posts it.

How it works, and every decision behind it, is in [DECISIONS.md](DECISIONS.md).

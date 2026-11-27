# Discord Selfbot MCP — Render Deploy Steps

**Scope: sirf agent account `@harsh_ai_agent`. Personal account `@h4rsh____` kabhi nahi.**
Ye package me **koi token nahi hai** — token tu khud Render dashboard me dalega,
Muse ko token dikhega bhi nahi, milega bhi nahi.

## Package me kya hai

| File | Kaam |
|---|---|
| `Dockerfile` | Python 3.12 image, MCP server (pinned v1.8.1) install karta hai |
| `requirements.txt` | Upstream MCP, exact commit pin ke saath |
| `gateway.py` | Public darwaza: `x-mcp-key` bina koi MCP request andar nahi jati |
| `start.sh` | MCP ko andar (loopback:7781) chalata hai, gateway ko bahar ($PORT) |
| `render.yaml` | Render blueprint — dono secret `sync: false` (repo me save nahi hote) |
| `.env.example` | Sirf variable ke naam, koi value nahi |

Kyun gateway chahiye: upstream MCP ka HTTP mode sirf localhost pe chalta hai
aur usme koi password nahi hai — use seedha internet pe kholna matlab jo bhi
URL dhund le, wo agent account se message bhej sake. Gateway wahi rokta hai.

## Deploy — tere steps (lagbhag 10 minute)

1. **GitHub repo banao** (jaise `likes-backend` banaya tha):
   - github.com > New repository > naam: `discord-selfbot-mcp` > Create
   - Is zip ki saari files repo ke root me upload karo
     (GitHub web pe: "uploading an existing file")
2. **Render pe service banao:**
   - render.com > New > Web Service > apna naya GitHub repo chuno
   - Runtime: **Docker** (render.yaml milte hi Render khud pehchan lega)
   - Plan: **Free**
3. **Environment variables — sirf tu dalega:**
   - Render service > Environment > Add:
     - `DISCORD_TOKEN` = agent account ka token (khud daal, chat me mat bhej)
     - `MCP_ACCESS_KEY` = ek lamba random password jo **tu invent karega**
       (yahi key baad me secure panel se mujhe deni hai — token nahi, sirf ye key)
   - Save > service khud redeploy hoga
4. **Check:**
   - Browser me `https://<tera-service>.onrender.com/health` kholo
   - `{"ok": true, "discord_token_set": true, "access_key_set": true}` aana chahiye
   - Ye line aaye to mujhe bol de: **"Render live hai"** — aur MCP_ACCESS_KEY
     secure panel se de de. Phir mai wahi se jud ke `list_guilds` test karunga.

## Sach wali baatein (pehle se jaan le)

- **Free plan sota hai:** 15 min idle = service so jati hai, pehli call pe
  ~50 sec lagta hai jagane me, aur sote hi Discord connection toot jata hai
  (jagne pe khud jud jayega). Ye likes-backend jaisa hi behavior hai.
- **Build bhari hai:** iski dependencies badi hai (voice/captcha wale
  package). Pehla Docker build time lega; free plan pe build fail ho to
  mujhe Render ka build log bhej dena, mai package halka karke dunga.
- **Risk wahi hai:** user-account automation Discord ToS ke against hai —
  agent account pe ban aaye to wo tera call hai, tu pehle bol chuka hai.
- **URL + key kisi ko mat de:** jiske paas dono hai, wo agent account se
  kuch bhi kar sakta hai. Key badalni ho to Render env me badal ke redeploy.

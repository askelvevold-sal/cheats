# Machine setup — Neovim + VSCode

Replicates the home-machine editor setup on a new Windows machine. Five steps, ~5 minutes.

## 1. Install Neovim

```powershell
winget install Neovim.Neovim
```

Installs to `C:\Program Files\Neovim`. Verify with `nvim --version` in a **new** terminal (needs 0.10+ for the VSCode extension).

## 2. Install the VSCode extension

```powershell
code --install-extension asvetliakov.vscode-neovim
```

This is **vscode-neovim** (embeds real Neovim), not VSCodeVim (a reimplementation). Settings for VSCodeVim are ignored by it.

## 3. VSCode settings

Add to `settings.json` (`Ctrl+Shift+P` → "Preferences: Open User Settings (JSON)"):

```json
{
  "vscode-neovim.neovimExecutablePaths.win32": "C:\\Program Files\\Neovim\\bin\\nvim.exe",
  "extensions.experimental.affinity": {
    "asvetliakov.vscode-neovim": 1
  },
  "editor.lineNumbers": "relative"
}
```

The affinity setting runs the extension in its own process — noticeably lower input latency.

## 4. Neovim config

Save as `%LOCALAPPDATA%\nvim\init.lua` (i.e. `C:\Users\<you>\AppData\Local\nvim\init.lua` — create the folder if needed):

```lua
-- Neovim config — loaded both by terminal nvim and the vscode-neovim extension.

-- ============================================================
-- Norwegian keyboard helpers
-- ============================================================

-- ø → :  (command mode without Shift+.)
vim.keymap.set({ "n", "v" }, "ø", ":")

-- - → /  and  _ (shift+-) → ?  (search forward/backward on the same key)
vim.keymap.set({ "n", "v" }, "-", "/")
vim.keymap.set({ "n", "v" }, "_", "?")

-- æ → $ and å → ^  (jump to end/start of line without AltGr gymnastics)
vim.keymap.set({ "n", "v", "o" }, "æ", "$")
vim.keymap.set({ "n", "v", "o" }, "å", "^")

-- ' → "  and  * (shift+') → @  (register prefix and macro playback on one key)
-- Note: this shadows ' (jump to mark); the old * lives on + instead (below)
vim.keymap.set({ "n", "v" }, "'", '"')
vim.keymap.set({ "n", "v" }, "*", "@")

-- + → *  and  ? (shift++) → #  (search word under cursor, forward/backward)
-- Both were free: + duplicates Enter, and ? was replaced by the _ remap
vim.keymap.set({ "n", "v" }, "+", "*")
vim.keymap.set({ "n", "v" }, "?", "#")

-- ============================================================
-- General settings
-- ============================================================

-- Use the system clipboard for all yank/delete/paste operations
vim.opt.clipboard = "unnamedplus"

-- Case-insensitive search, unless the query contains an uppercase letter
vim.opt.ignorecase = true
vim.opt.smartcase = true

-- Briefly highlight yanked text so you can see what you copied
vim.api.nvim_create_autocmd("TextYankPost", {
  callback = function() vim.hl.on_yank() end,
})

-- ============================================================
-- Plugins (lazy.nvim — auto-installs itself and plugins on first start)
-- ============================================================

local lazypath = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
if not (vim.uv or vim.loop).fs_stat(lazypath) then
  vim.fn.system({
    "git", "clone", "--filter=blob:none",
    "https://github.com/folke/lazy.nvim.git", "--branch=stable", lazypath,
  })
end
vim.opt.rtp:prepend(lazypath)

require("lazy").setup({
  {
    "folke/flash.nvim",
    event = "VeryLazy",
    opts = {},
    keys = {
      { "s", mode = { "n", "x", "o" }, function() require("flash").jump() end, desc = "Flash jump" },
      -- S in visual mode belongs to nvim-surround (wrap selection), so no "x" here
      { "S", mode = { "n", "o" }, function() require("flash").treesitter() end, desc = "Flash treesitter select" },
      { "r", mode = "o", function() require("flash").remote() end, desc = "Remote flash" },
    },
  },
  {
    "kylechui/nvim-surround",
    version = "^3.0.0",
    event = "VeryLazy",
    opts = {},
  },
})

-- ============================================================
-- Settings that only apply in terminal nvim (VSCode handles UI itself)
-- ============================================================
if not vim.g.vscode then
  vim.opt.number = true
  vim.opt.relativenumber = true
  vim.opt.expandtab = true
  vim.opt.shiftwidth = 4
  vim.opt.tabstop = 4
  vim.opt.undofile = true -- persistent undo across sessions
end
```

Requires git on PATH (lazy.nvim installs plugins by cloning them).

## 5. Install plugins & verify

```powershell
nvim --headless "+Lazy! sync" +qa
```

Then restart VSCode. Quick checks:

- `ø` opens the command line, `-` searches
- `s` + two characters shows flash jump labels
- `ysiw"` wraps the word under the cursor in quotes
- `'ayy` then `'ap` yanks and pastes via register *a*

If the extension can't find Neovim, re-check the path in step 3 and restart VSCode.

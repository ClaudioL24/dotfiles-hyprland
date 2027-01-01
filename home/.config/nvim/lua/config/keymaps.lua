-- Keymaps are automatically loaded on the VeryLazy event
-- Default keymaps that are always set: https://github.com/LazyVim/LazyVim/blob/main/lua/lazyvim/config/keymaps.lua
-- Add any additional keymaps here
-- -- Ejecuta la celda donde está el cursor
vim.keymap.set("n", "<leader>r", function()
  local inicio = vim.fn.search("^# %%", "bcnW") -- marca de arriba
  local siguiente = vim.fn.search("^# %%", "nW") -- marca de abajo
  local fin = siguiente > 0 and siguiente - 1 or vim.fn.line("$")
  vim.fn.MoltenEvaluateRange(inicio + 1, fin)
end, { desc = "Ejecutar celda" })
vim.keymap.set("n", "<leader>mi", "<cmd>MoltenInit<CR>", { desc = "Iniciar kernel" })

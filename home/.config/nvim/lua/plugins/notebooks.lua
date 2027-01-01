-- 1. Indica a Neovim qué Python y qué herramientas usar
vim.g.python3_host_prog = vim.fn.expand("~/.virtualenvs/neovim/bin/python")
vim.env.PATH = vim.fn.expand("~/.virtualenvs/neovim/bin") .. ":" .. vim.env.PATH

return {
  -- 2. Muestra el .ipynb como código Python
  {
    "GCBallesteros/jupytext.nvim",
    lazy = false,
    opts = { style = "percent", output_extension = "py", force_ft = "python" },
  },
  -- 3. Dibuja imágenes dentro de kitty
  {
    "3rd/image.nvim",
    opts = { backend = "kitty", processor = "magick_cli", max_height_window_percentage = 35 },
  },
  -- 4. Ejecuta las celdas en el kernel
  {
    "benlubas/molten-nvim",
    lazy = false,
    build = ":UpdateRemotePlugins",
    dependencies = { "3rd/image.nvim" },
    init = function()
      vim.g.molten_image_provider = "image.nvim"
      vim.g.molten_virt_text_output = true -- el resultado queda bajo la celda
      vim.g.molten_image_location = "both" -- también los gráficos
      vim.g.molten_output_win_max_height = 40
    end,
  },
}

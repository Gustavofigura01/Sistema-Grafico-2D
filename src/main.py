"""
Sistema Gráfico Iterativo 2D - Interface Moderna
=================================================
Interface gráfica com tema escuro moderno.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import sys

# Imports do sistema
from half_edge import HalfEdgeMesh, create_rectangle, create_triangle
from obj_parser import SceneManager, export_obj
from transform import translate_mesh, scale_mesh, rotate_mesh, shear_mesh
from viewport import Viewport
from clipping import cohen_sutherland_clip, xiaolin_wu_line


class ModernTheme:
    """Gerenciador de tema moderno para a aplicação."""
    
    # Cores do tema escuro
    DARK = {
        'bg_primary': '#1e1e1e',      # Fundo principal
        'bg_secondary': '#252526',     # Fundo secundário
        'bg_tertiary': '#2d2d30',      # Fundo de cards
        'bg_input': '#3c3c3c',         # Fundo de inputs
        'bg_hover': '#404040',         # Hover
        'bg_selected': '#094771',      # Item selecionado
        'fg_primary': '#e0e0e0',       # Texto principal
        'fg_secondary': '#a0a0a0',     # Texto secundário
        'fg_disabled': '#606060',      # Texto desabilitado
        'accent': '#007acc',           # Cor de destaque (azul)
        'accent_hover': '#1c97ea',     # Hover do accent
        'border': '#3c3c3c',           # Bordas
        'border_focus': '#007acc',     # Borda com foco
        'success': '#4caf50',          # Verde
        'warning': '#ff9800',          # Laranja
        'error': '#f44336',            # Vermelho
        'canvas_bg': '#1a1a1a',        # Fundo do canvas
        'canvas_grid': '#2a2a2a',      # Grid do canvas
    }
    
    # Cores do tema claro
    LIGHT = {
        'bg_primary': '#f5f5f5',       # Fundo principal
        'bg_secondary': '#e8e8e8',     # Fundo secundário
        'bg_tertiary': '#ffffff',      # Fundo de cards
        'bg_input': '#ffffff',         # Fundo de inputs
        'bg_hover': '#e0e0e0',         # Hover
        'bg_selected': '#0078d4',      # Item selecionado
        'fg_primary': '#1a1a1a',       # Texto principal
        'fg_secondary': '#666666',     # Texto secundário
        'fg_disabled': '#999999',      # Texto desabilitado
        'accent': '#0078d4',           # Cor de destaque (azul)
        'accent_hover': '#106ebe',     # Hover do accent
        'border': '#d0d0d0',           # Bordas
        'border_focus': '#0078d4',     # Borda com foco
        'success': '#107c10',          # Verde
        'warning': '#ff8c00',          # Laranja
        'error': '#d13438',            # Vermelho
        'canvas_bg': '#ffffff',        # Fundo do canvas
        'canvas_grid': '#f0f0f0',      # Grid do canvas
    }
    
    # Cores para objetos no canvas
    OBJECT_COLORS_DARK = [
        '#61afef',  # Azul claro
        '#98c379',  # Verde
        '#e5c07b',  # Amarelo
        '#c678dd',  # Roxo
        '#e06c75',  # Vermelho
        '#56b6c2',  # Ciano
        '#d19a66',  # Laranja
        '#be5046',  # Vermelho escuro
    ]
    
    OBJECT_COLORS_LIGHT = [
        '#0066cc',  # Azul
        '#2e7d32',  # Verde
        '#f57c00',  # Laranja
        '#7b1fa2',  # Roxo
        '#c62828',  # Vermelho
        '#00838f',  # Ciano
        '#ef6c00',  # Laranja escuro
        '#ad1457',  # Rosa
    ]
    
    @classmethod
    def apply(cls, root, dark_mode=True):
        """Aplica o tema moderno à aplicação."""
        style = ttk.Style(root)
        
        # Usar tema 'clam' como base (mais customizável)
        style.theme_use('clam')
        
        colors = cls.DARK if dark_mode else cls.LIGHT
        
        # === Frame ===
        style.configure('TFrame', background=colors['bg_primary'])
        style.configure('Card.TFrame', background=colors['bg_tertiary'])
        
        # === Label ===
        style.configure('TLabel', 
                        background=colors['bg_primary'],
                        foreground=colors['fg_primary'],
                        font=('Segoe UI', 10))
        
        style.configure('Header.TLabel',
                        background=colors['bg_primary'],
                        foreground=colors['fg_primary'],
                        font=('Segoe UI', 11, 'bold'))
        
        style.configure('Title.TLabel',
                        background=colors['bg_primary'],
                        foreground=colors['accent'],
                        font=('Segoe UI', 12, 'bold'))
        
        style.configure('Info.TLabel',
                        background=colors['bg_tertiary'],
                        foreground=colors['fg_secondary'],
                        font=('Segoe UI', 9))
        
        # === Button ===
        style.configure('TButton',
                        background=colors['bg_input'],
                        foreground=colors['fg_primary'],
                        borderwidth=0,
                        focuscolor=colors['accent'],
                        font=('Segoe UI', 9),
                        padding=(10, 5))
        
        style.map('TButton',
                  background=[('active', colors['bg_hover']),
                              ('pressed', colors['accent']),
                              ('disabled', colors['bg_secondary'])],
                  foreground=[('disabled', colors['fg_disabled'])])
        
        # Botão de destaque (accent)
        style.configure('Accent.TButton',
                        background=colors['accent'],
                        foreground='white',
                        font=('Segoe UI', 9, 'bold'))
        
        style.map('Accent.TButton',
                  background=[('active', colors['accent_hover']),
                              ('pressed', '#005a9e')])
        
        # === Entry ===
        style.configure('TEntry',
                        fieldbackground=colors['bg_input'],
                        foreground=colors['fg_primary'],
                        insertcolor=colors['fg_primary'],
                        borderwidth=1,
                        relief='flat',
                        padding=5)
        
        style.map('TEntry',
                  fieldbackground=[('focus', colors['bg_hover'] if dark_mode else '#f0f0f0')],
                  bordercolor=[('focus', colors['accent'])])
        
        # === Checkbutton ===
        style.configure('TCheckbutton',
                        background=colors['bg_tertiary'],
                        foreground=colors['fg_primary'],
                        font=('Segoe UI', 9))
        
        style.map('TCheckbutton',
                  background=[('active', colors['bg_tertiary'])],
                  foreground=[('disabled', colors['fg_disabled'])])
        
        # === LabelFrame ===
        style.configure('TLabelframe',
                        background=colors['bg_tertiary'],
                        foreground=colors['fg_primary'],
                        borderwidth=1,
                        relief='flat')
        
        style.configure('TLabelframe.Label',
                        background=colors['bg_tertiary'],
                        foreground=colors['accent'],
                        font=('Segoe UI', 9, 'bold'))
        
        # === Separator ===
        style.configure('TSeparator',
                        background=colors['border'])
        
        # === Scrollbar ===
        style.configure('TScrollbar',
                        background=colors['bg_secondary'],
                        troughcolor=colors['bg_primary'],
                        borderwidth=0,
                        arrowsize=14)
        
        style.map('TScrollbar',
                  background=[('active', colors['bg_hover'])])
        
        # Configurar root
        root.configure(bg=colors['bg_primary'])
        
        return colors


class ModernListbox(tk.Canvas):
    """Listbox moderna customizada com visual dark."""
    
    def __init__(self, parent, colors, height=6, **kwargs):
        super().__init__(parent, 
                         bg=colors['bg_input'],
                         highlightthickness=1,
                         highlightbackground=colors['border'],
                         highlightcolor=colors['accent'],
                         **kwargs)
        
        self.colors = colors
        self.items = []
        self.selected_index = -1
        self.item_height = 28
        self.visible_items = height
        
        self.configure(height=self.item_height * height)
        
        # Bindings
        self.bind('<Button-1>', self._on_click)
        self.bind('<MouseWheel>', self._on_scroll)
        self.bind('<Button-4>', self._on_scroll)
        self.bind('<Button-5>', self._on_scroll)
        
        self.scroll_offset = 0
        self._callback = None
    
    def set_callback(self, callback):
        """Define callback para seleção."""
        self._callback = callback
    
    def insert(self, index, item):
        """Adiciona item à lista."""
        if index == tk.END:
            self.items.append(item)
        else:
            self.items.insert(index, item)
        self._redraw_list()
    
    def clear_items(self):
        """Limpa todos os itens."""
        self.items.clear()
        self.selected_index = -1
        self._redraw_list()
    
    def delete(self, start, end=None):
        """Remove itens da lista."""
        if start == 0 and end == tk.END:
            self.clear_items()
    
    def select_set(self, index):
        """Seleciona item por índice."""
        if 0 <= index < len(self.items):
            self.selected_index = index
            self._redraw_list()
    
    def curselection(self):
        """Retorna índice selecionado."""
        if self.selected_index >= 0:
            return (self.selected_index,)
        return ()
    
    def get(self, index):
        """Retorna item por índice."""
        if 0 <= index < len(self.items):
            return self.items[index]
        return None
    
    def _on_click(self, event):
        """Handle click."""
        index = (event.y // self.item_height) + self.scroll_offset
        if 0 <= index < len(self.items):
            self.selected_index = index
            self._redraw_list()
            if self._callback:
                self._callback(None)
    
    def _on_scroll(self, event):
        """Handle scroll."""
        if event.delta:
            delta = -1 if event.delta > 0 else 1
        elif event.num == 4:
            delta = -1
        else:
            delta = 1
        
        max_offset = max(0, len(self.items) - self.visible_items)
        self.scroll_offset = max(0, min(max_offset, self.scroll_offset + delta))
        self._redraw_list()
    
    def _redraw_list(self):
        """Redesenha a lista."""
        # Usar método do Canvas pai
        super().delete('all')
        
        for i, item in enumerate(self.items[self.scroll_offset:self.scroll_offset + self.visible_items]):
            actual_index = i + self.scroll_offset
            y = i * self.item_height
            
            # Fundo do item
            if actual_index == self.selected_index:
                bg = self.colors['bg_selected']
                fg = 'white'
            else:
                bg = self.colors['bg_input']
                fg = self.colors['fg_primary']
            
            self.create_rectangle(0, y, self.winfo_width(), y + self.item_height,
                                  fill=bg, outline='')
            
            # Indicador de seleção
            if actual_index == self.selected_index:
                self.create_rectangle(0, y, 3, y + self.item_height,
                                      fill=self.colors['accent'], outline='')
            
            # Texto
            self.create_text(15, y + self.item_height // 2,
                           text=item, anchor='w',
                           fill=fg, font=('Segoe UI', 10))


class GraphicsApp:
    """Aplicação principal do Sistema Gráfico 2D."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Sistema Gráfico 2D")
        self.root.geometry("1100x750")
        self.root.minsize(900, 600)
        
        # Estado do tema
        self.dark_mode = True
        self.colors = ModernTheme.apply(root, self.dark_mode)
        
        # Estado
        self.scene = SceneManager()
        self.viewport = Viewport()
        self.selected_object: str = None
        self.use_antialiasing = tk.BooleanVar(value=True)
        self.show_vertices = tk.BooleanVar(value=False)
        self.show_grid = tk.BooleanVar(value=True)
        
        # Cores dos objetos
        self.object_colors: dict = {}
        self.color_index = 0
        
        # Pan state
        self.pan_start = None
        
        # Referências para widgets que precisam ser atualizados
        self.theme_widgets = {}
        self.card_frames = []  # Lista de cards para atualização de tema
        
        # Construir interface
        self._build_ui()
        
        # Carregar exemplo
        self._load_example()
    
    def _build_ui(self):
        """Constrói a interface moderna."""
        
        # === Container Principal ===
        main_container = ttk.Frame(self.root, style='TFrame')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # === Barra Superior (Título) ===
        self._build_header(main_container)
        
        # === Área Principal ===
        content = ttk.Frame(main_container, style='TFrame')
        content.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # === Painel Esquerdo ===
        self._build_left_panel(content)
        
        # === Área do Canvas ===
        self._build_canvas(content)
        
        # === Status Bar ===
        self._build_status_bar()
    
    def _build_header(self, parent):
        """Constrói a barra superior."""
        header = ttk.Frame(parent, style='TFrame')
        header.pack(fill=tk.X, padx=10, pady=10)
        self.theme_widgets['header'] = header
        
        # Título
        title = ttk.Label(header, text="⬡ Sistema Gráfico 2D", style='Title.TLabel')
        title.pack(side=tk.LEFT)
        self.theme_widgets['title'] = title
        
        # Subtítulo
        subtitle = ttk.Label(header, text="Half-Edge • Xiaolin Wu • Transformações",
                            style='Info.TLabel')
        subtitle.pack(side=tk.LEFT, padx=(15, 0))
        self.theme_widgets['subtitle'] = subtitle
        
        # Botões da direita
        btn_frame = ttk.Frame(header, style='TFrame')
        btn_frame.pack(side=tk.RIGHT)
        
        # Botão de tema
        self.theme_btn = ttk.Button(btn_frame, text="☀️ Claro", 
                                    command=self._toggle_theme,
                                    style='TButton', width=10)
        self.theme_btn.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(btn_frame, text="📁 Abrir", command=self._open_file,
                  style='TButton').pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="💾 Salvar", command=self._export_file,
                  style='TButton').pack(side=tk.LEFT, padx=2)
    
    def _build_left_panel(self, parent):
        """Constrói o painel esquerdo."""
        left_panel = ttk.Frame(parent, style='TFrame', width=280)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # === Card: Objetos ===
        self._build_objects_card(left_panel)
        
        # === Card: Transformações ===
        self._build_transform_card(left_panel)
        
        # === Card: Viewport ===
        self._build_viewport_card(left_panel)
        
        # === Card: Opções ===
        self._build_options_card(left_panel)
        
        # === Card: Info ===
        self._build_info_card(left_panel)
    
    def _build_objects_card(self, parent):
        """Card de objetos."""
        card = self._create_card(parent, "OBJETOS")
        
        # Lista customizada
        self.object_listbox = ModernListbox(card, self.colors, height=5, width=250)
        self.object_listbox.pack(fill=tk.X, pady=(5, 10))
        self.object_listbox.set_callback(self._on_object_select)
        
        # Botões
        btn_frame = ttk.Frame(card, style='Card.TFrame')
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="+ Novo", command=self._add_new_object,
                  style='TButton', width=8).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="− Remover", command=self._remove_object,
                  style='TButton', width=10).pack(side=tk.LEFT)
    
    def _build_transform_card(self, parent):
        """Card de transformações."""
        card = self._create_card(parent, "TRANSFORMAÇÕES")
        
        # Translação
        trans_frame = ttk.Frame(card, style='Card.TFrame')
        trans_frame.pack(fill=tk.X, pady=(5, 8))
        
        ttk.Label(trans_frame, text="Mover", style='Info.TLabel', width=8).pack(side=tk.LEFT)
        
        ttk.Label(trans_frame, text="X", style='Info.TLabel').pack(side=tk.LEFT, padx=(5, 2))
        self.trans_x = ttk.Entry(trans_frame, width=5, style='TEntry')
        self.trans_x.insert(0, "10")
        self.trans_x.pack(side=tk.LEFT)
        
        ttk.Label(trans_frame, text="Y", style='Info.TLabel').pack(side=tk.LEFT, padx=(8, 2))
        self.trans_y = ttk.Entry(trans_frame, width=5, style='TEntry')
        self.trans_y.insert(0, "10")
        self.trans_y.pack(side=tk.LEFT)
        
        ttk.Button(trans_frame, text="▶", command=self._apply_translation,
                  width=3).pack(side=tk.RIGHT)
        
        # Escala
        scale_frame = ttk.Frame(card, style='Card.TFrame')
        scale_frame.pack(fill=tk.X, pady=(0, 8))
        
        ttk.Label(scale_frame, text="Escala", style='Info.TLabel', width=8).pack(side=tk.LEFT)
        
        ttk.Label(scale_frame, text="X", style='Info.TLabel').pack(side=tk.LEFT, padx=(5, 2))
        self.scale_x = ttk.Entry(scale_frame, width=5, style='TEntry')
        self.scale_x.insert(0, "1.5")
        self.scale_x.pack(side=tk.LEFT)
        
        ttk.Label(scale_frame, text="Y", style='Info.TLabel').pack(side=tk.LEFT, padx=(8, 2))
        self.scale_y = ttk.Entry(scale_frame, width=5, style='TEntry')
        self.scale_y.insert(0, "1.5")
        self.scale_y.pack(side=tk.LEFT)
        
        ttk.Button(scale_frame, text="▶", command=self._apply_scale,
                  width=3).pack(side=tk.RIGHT)
        
        # Rotação
        rot_frame = ttk.Frame(card, style='Card.TFrame')
        rot_frame.pack(fill=tk.X, pady=(0, 8))
        
        ttk.Label(rot_frame, text="Rotação", style='Info.TLabel', width=8).pack(side=tk.LEFT)
        
        ttk.Label(rot_frame, text="°", style='Info.TLabel').pack(side=tk.LEFT, padx=(5, 2))
        self.rotation_angle = ttk.Entry(rot_frame, width=5, style='TEntry')
        self.rotation_angle.insert(0, "45")
        self.rotation_angle.pack(side=tk.LEFT)
        
        ttk.Button(rot_frame, text="▶", command=self._apply_rotation,
                  width=3).pack(side=tk.RIGHT)
        
        # Cisalhamento
        shear_frame = ttk.Frame(card, style='Card.TFrame')
        shear_frame.pack(fill=tk.X)
        
        ttk.Label(shear_frame, text="Cisalhar", style='Info.TLabel', width=8).pack(side=tk.LEFT)
        
        ttk.Label(shear_frame, text="X", style='Info.TLabel').pack(side=tk.LEFT, padx=(5, 2))
        self.shear_x = ttk.Entry(shear_frame, width=5, style='TEntry')
        self.shear_x.insert(0, "0.3")
        self.shear_x.pack(side=tk.LEFT)
        
        ttk.Label(shear_frame, text="Y", style='Info.TLabel').pack(side=tk.LEFT, padx=(8, 2))
        self.shear_y = ttk.Entry(shear_frame, width=5, style='TEntry')
        self.shear_y.insert(0, "0")
        self.shear_y.pack(side=tk.LEFT)
        
        ttk.Button(shear_frame, text="▶", command=self._apply_shear,
                  width=3).pack(side=tk.RIGHT)
    
    def _build_viewport_card(self, parent):
        """Card de viewport."""
        card = self._create_card(parent, "VIEWPORT")
        
        btn_frame = ttk.Frame(card, style='Card.TFrame')
        btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(btn_frame, text="🔍+", command=self._zoom_in,
                  width=5).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="🔍−", command=self._zoom_out,
                  width=5).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="⊡ Fit", command=self._fit_all,
                  width=6).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="↺ Reset", command=self._reset_view,
                  width=7).pack(side=tk.LEFT)
    
    def _build_options_card(self, parent):
        """Card de opções."""
        card = self._create_card(parent, "OPÇÕES")
        
        ttk.Checkbutton(card, text="Anti-aliasing (Xiaolin Wu)",
                        variable=self.use_antialiasing,
                        command=self._redraw,
                        style='TCheckbutton').pack(anchor='w', pady=2)
        
        ttk.Checkbutton(card, text="Mostrar vértices",
                        variable=self.show_vertices,
                        command=self._redraw,
                        style='TCheckbutton').pack(anchor='w', pady=2)
        
        ttk.Checkbutton(card, text="Mostrar grid",
                        variable=self.show_grid,
                        command=self._redraw,
                        style='TCheckbutton').pack(anchor='w', pady=2)
    
    def _build_info_card(self, parent):
        """Card de informações."""
        card = self._create_card(parent, "INFORMAÇÕES")
        
        self.info_label = ttk.Label(card, text="Nenhum objeto selecionado",
                                    style='Info.TLabel', wraplength=250,
                                    justify=tk.LEFT)
        self.info_label.pack(anchor='w', fill=tk.X)
    
    def _create_card(self, parent, title):
        """Cria um card com título."""
        # Container externo
        outer = ttk.Frame(parent, style='TFrame')
        outer.pack(fill=tk.X, pady=(0, 10))
        
        # Título
        ttk.Label(outer, text=title, style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        
        # Card interno
        card = tk.Frame(outer, bg=self.colors['bg_tertiary'],
                       highlightthickness=1,
                       highlightbackground=self.colors['border'])
        card.pack(fill=tk.X)
        
        # Adicionar à lista para atualização de tema
        self.card_frames.append(card)
        
        # Padding interno
        inner = ttk.Frame(card, style='Card.TFrame')
        inner.pack(fill=tk.BOTH, padx=12, pady=10)
        
        return inner
    
    def _build_canvas(self, parent):
        """Constrói a área do canvas."""
        canvas_frame = ttk.Frame(parent, style='TFrame')
        canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Canvas com borda
        self.canvas = tk.Canvas(canvas_frame,
                               bg=self.colors['canvas_bg'],
                               highlightthickness=1,
                               highlightbackground=self.colors['border'])
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Eventos
        self.canvas.bind('<Configure>', self._on_resize)
        self.canvas.bind('<Button-1>', self._on_mouse_down)
        self.canvas.bind('<B1-Motion>', self._on_mouse_drag)
        self.canvas.bind('<ButtonRelease-1>', self._on_mouse_up)
        self.canvas.bind('<MouseWheel>', self._on_scroll)
        self.canvas.bind('<Button-4>', self._on_scroll)
        self.canvas.bind('<Button-5>', self._on_scroll)
    
    def _build_status_bar(self):
        """Constrói a barra de status."""
        self.status_frame = tk.Frame(self.root, bg=self.colors['bg_secondary'], height=28)
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_frame.pack_propagate(False)
        
        # Indicador de status
        self.status_indicator = tk.Canvas(self.status_frame, width=10, height=10,
                                         bg=self.colors['bg_secondary'],
                                         highlightthickness=0)
        self.status_indicator.pack(side=tk.LEFT, padx=(10, 5), pady=9)
        self.status_indicator.create_oval(0, 0, 10, 10, fill=self.colors['success'], outline='')
        
        # Texto de status
        self.status_var = tk.StringVar(value="Pronto")
        self.status_label = tk.Label(self.status_frame, textvariable=self.status_var,
                               bg=self.colors['bg_secondary'],
                               fg=self.colors['fg_secondary'],
                               font=('Segoe UI', 9))
        self.status_label.pack(side=tk.LEFT)
        
        # Info da direita
        self.zoom_label = tk.Label(self.status_frame, text="Zoom: 100%",
                                  bg=self.colors['bg_secondary'],
                                  fg=self.colors['fg_secondary'],
                                  font=('Segoe UI', 9))
        self.zoom_label.pack(side=tk.RIGHT, padx=10)
        
        self.help_label = tk.Label(self.status_frame, text="Arraste: Pan │ Scroll: Zoom",
                             bg=self.colors['bg_secondary'],
                             fg=self.colors['fg_disabled'],
                             font=('Segoe UI', 9))
        self.help_label.pack(side=tk.RIGHT, padx=10)
    
    # =========================================================================
    # Eventos
    # =========================================================================
    
    def _on_resize(self, event):
        self.viewport.set_screen_size(event.width, event.height)
        self._redraw()
    
    def _on_mouse_down(self, event):
        self.pan_start = (event.x, event.y)
    
    def _on_mouse_drag(self, event):
        if self.pan_start:
            dx = event.x - self.pan_start[0]
            dy = event.y - self.pan_start[1]
            self.viewport.pan(dx, dy)
            self.pan_start = (event.x, event.y)
            self._redraw()
    
    def _on_mouse_up(self, event):
        self.pan_start = None
    
    def _on_scroll(self, event):
        if event.delta:
            factor = 1.1 if event.delta > 0 else 0.9
        elif event.num == 4:
            factor = 1.1
        elif event.num == 5:
            factor = 0.9
        else:
            return
        
        self.viewport.zoom(factor, event.x, event.y)
        self._update_zoom_label()
        self._redraw()
    
    def _on_object_select(self, event):
        selection = self.object_listbox.curselection()
        if selection:
            self.selected_object = self.object_listbox.get(selection[0])
            self._update_info()
            self._redraw()
    
    # =========================================================================
    # Ações
    # =========================================================================
    
    def _open_file(self):
        filepath = filedialog.askopenfilename(
            title="Abrir arquivo OBJ",
            filetypes=[("Wavefront OBJ", "*.obj"), ("Todos", "*.*")]
        )
        if filepath:
            try:
                names = self.scene.load_obj(filepath)
                self._assign_colors(names)
                self._update_object_list()
                self._fit_all()
                self._set_status(f"Carregado: {', '.join(names)}", 'success')
            except Exception as e:
                self._set_status(f"Erro ao carregar", 'error')
                messagebox.showerror("Erro", f"Erro ao carregar arquivo:\n{e}")
    
    def _export_file(self):
        if not self.scene.objects:
            messagebox.showwarning("Aviso", "Nenhum objeto para exportar")
            return
        
        filepath = filedialog.asksaveasfilename(
            title="Exportar OBJ",
            defaultextension=".obj",
            filetypes=[("Wavefront OBJ", "*.obj")]
        )
        if filepath:
            try:
                export_obj(self.scene.get_all_objects(), filepath)
                self._set_status(f"Exportado: {os.path.basename(filepath)}", 'success')
            except Exception as e:
                self._set_status("Erro ao exportar", 'error')
                messagebox.showerror("Erro", f"Erro ao exportar:\n{e}")
    
    def _add_new_object(self):
        """Adiciona novo objeto de exemplo."""
        import random
        x = random.randint(50, 200)
        y = random.randint(50, 150)
        
        obj = create_rectangle(x, y, 80, 60, f"Objeto_{len(self.scene.objects) + 1}")
        name = self.scene.add_object(obj)
        self._assign_colors([name])
        self._update_object_list()
        self._redraw()
        self._set_status(f"Novo objeto criado: {name}", 'success')
    
    def _remove_object(self):
        if self.selected_object:
            self.scene.remove_object(self.selected_object)
            self._set_status(f"Removido: {self.selected_object}", 'warning')
            self.selected_object = None
            self._update_object_list()
            self._redraw()
    
    def _load_example(self):
        quad = create_rectangle(50, 50, 100, 80, "Retângulo")
        tri = create_triangle(200, 50, 280, 50, 240, 120, "Triângulo")
        
        self.scene.add_object(quad)
        self.scene.add_object(tri)
        
        self._assign_colors(self.scene.get_object_names())
        self._update_object_list()
        self._fit_all()
    
    # =========================================================================
    # Transformações
    # =========================================================================
    
    def _get_selected_mesh(self):
        if not self.selected_object:
            self._set_status("Selecione um objeto primeiro", 'warning')
            return None
        return self.scene.get_object(self.selected_object)
    
    def _apply_translation(self):
        mesh = self._get_selected_mesh()
        if mesh:
            try:
                tx = float(self.trans_x.get())
                ty = float(self.trans_y.get())
                translate_mesh(mesh, tx, ty)
                self._redraw()
                self._set_status(f"Translação ({tx}, {ty}) aplicada", 'success')
            except ValueError:
                self._set_status("Valores inválidos", 'error')
    
    def _apply_scale(self):
        mesh = self._get_selected_mesh()
        if mesh:
            try:
                sx = float(self.scale_x.get())
                sy = float(self.scale_y.get())
                scale_mesh(mesh, sx, sy, center=True)
                self._redraw()
                self._set_status(f"Escala ({sx}, {sy}) aplicada", 'success')
            except ValueError:
                self._set_status("Valores inválidos", 'error')
    
    def _apply_rotation(self):
        mesh = self._get_selected_mesh()
        if mesh:
            try:
                angle = float(self.rotation_angle.get())
                rotate_mesh(mesh, angle, center=True)
                self._redraw()
                self._set_status(f"Rotação {angle}° aplicada", 'success')
            except ValueError:
                self._set_status("Valor inválido", 'error')
    
    def _apply_shear(self):
        mesh = self._get_selected_mesh()
        if mesh:
            try:
                shx = float(self.shear_x.get())
                shy = float(self.shear_y.get())
                shear_mesh(mesh, shx, shy, center=True)
                self._redraw()
                self._set_status(f"Cisalhamento ({shx}, {shy}) aplicado", 'success')
            except ValueError:
                self._set_status("Valores inválidos", 'error')
    
    # =========================================================================
    # Viewport
    # =========================================================================
    
    def _zoom_in(self):
        self.viewport.zoom_in(1.3)
        self._update_zoom_label()
        self._redraw()
    
    def _zoom_out(self):
        self.viewport.zoom_out(1.3)
        self._update_zoom_label()
        self._redraw()
    
    def _fit_all(self):
        bbox = self.scene.get_scene_bounding_box()
        self.viewport.fit_to_bounds(*bbox, padding=0.15)
        self._update_zoom_label()
        self._redraw()
    
    def _reset_view(self):
        self.viewport.reset(0, 0, 300, 200)
        self._update_zoom_label()
        self._redraw()
    
    def _update_zoom_label(self):
        # Calcular zoom aproximado
        initial_width = 300
        current_width = self.viewport.world_width
        zoom = int((initial_width / current_width) * 100)
        self.zoom_label.config(text=f"Zoom: {zoom}%")
    
    # =========================================================================
    # Tema
    # =========================================================================
    
    def _toggle_theme(self):
        """Alterna entre tema escuro e claro."""
        self.dark_mode = not self.dark_mode
        self.colors = ModernTheme.apply(self.root, self.dark_mode)
        
        # Atualizar botão de tema
        if self.dark_mode:
            self.theme_btn.config(text="☀️ Claro")
        else:
            self.theme_btn.config(text="🌙 Escuro")
        
        # Atualizar cores dos objetos
        self._update_object_colors()
        
        # Atualizar componentes customizados
        self._apply_theme_to_widgets()
        
        # Redesenhar
        self._redraw()
        
        theme_name = "escuro" if self.dark_mode else "claro"
        self._set_status(f"Tema {theme_name} aplicado", 'success')
    
    def _update_object_colors(self):
        """Atualiza cores dos objetos para o tema atual."""
        color_list = ModernTheme.OBJECT_COLORS_DARK if self.dark_mode else ModernTheme.OBJECT_COLORS_LIGHT
        
        for i, name in enumerate(self.object_colors.keys()):
            self.object_colors[name] = color_list[i % len(color_list)]
    
    def _apply_theme_to_widgets(self):
        """Aplica tema aos widgets customizados."""
        # Canvas principal
        self.canvas.config(
            bg=self.colors['canvas_bg'],
            highlightbackground=self.colors['border']
        )
        
        # Lista de objetos
        self.object_listbox.colors = self.colors
        self.object_listbox.config(
            bg=self.colors['bg_input'],
            highlightbackground=self.colors['border']
        )
        self.object_listbox._redraw_list()
        
        # Status bar
        self.status_frame.config(bg=self.colors['bg_secondary'])
        self.status_label.config(
            bg=self.colors['bg_secondary'],
            fg=self.colors['fg_secondary']
        )
        self.zoom_label.config(
            bg=self.colors['bg_secondary'],
            fg=self.colors['fg_secondary']
        )
        self.help_label.config(
            bg=self.colors['bg_secondary'],
            fg=self.colors['fg_disabled']
        )
        self.status_indicator.config(bg=self.colors['bg_secondary'])
        
        # Cards (frames com tk.Frame)
        for card in self.card_frames:
            card.config(
                bg=self.colors['bg_tertiary'],
                highlightbackground=self.colors['border']
            )
    
    # =========================================================================
    # Renderização
    # =========================================================================
    
    def _redraw(self):
        """Redesenha o canvas."""
        self.canvas.delete('all')
        
        # Desenhar grid
        if self.show_grid.get():
            self._draw_grid()
        
        if not self.scene.objects:
            return
        
        # Limites de clipping
        margin = self.viewport.margin
        clip_xmin = margin
        clip_ymin = margin
        clip_xmax = self.viewport.screen_width - margin
        clip_ymax = self.viewport.screen_height - margin
        
        # Desenhar objetos
        for name, mesh in self.scene.objects.items():
            color = self.object_colors.get(name, '#ffffff')
            is_selected = (name == self.selected_object)
            line_width = 2 if is_selected else 1
            
            edges = mesh.get_edge_coords()
            
            for (x1, y1), (x2, y2) in edges:
                sx1, sy1 = self.viewport.world_to_screen(x1, y1)
                sx2, sy2 = self.viewport.world_to_screen(x2, y2)
                
                clipped = cohen_sutherland_clip(
                    sx1, sy1, sx2, sy2,
                    clip_xmin, clip_ymin, clip_xmax, clip_ymax
                )
                
                if clipped:
                    cx1, cy1, cx2, cy2 = clipped
                    
                    if self.use_antialiasing.get():
                        self._draw_aa_line(cx1, cy1, cx2, cy2, color)
                    else:
                        self.canvas.create_line(cx1, cy1, cx2, cy2,
                                               fill=color, width=line_width)
            
            # Vértices
            if self.show_vertices.get():
                for vertex in mesh.vertices:
                    sx, sy = self.viewport.world_to_screen(vertex.x, vertex.y)
                    if clip_xmin <= sx <= clip_xmax and clip_ymin <= sy <= clip_ymax:
                        r = 5 if is_selected else 4
                        self.canvas.create_oval(sx - r, sy - r, sx + r, sy + r,
                                               fill=color, outline=self.colors['canvas_bg'],
                                               width=2)
        
        self._update_info()
    
    def _draw_grid(self):
        """Desenha grid no canvas."""
        w = self.viewport.screen_width
        h = self.viewport.screen_height
        
        # Espaçamento do grid em pixels
        grid_spacing = 50
        
        color = self.colors['canvas_grid']
        
        # Linhas verticais
        for x in range(0, w, grid_spacing):
            self.canvas.create_line(x, 0, x, h, fill=color, dash=(2, 4))
        
        # Linhas horizontais
        for y in range(0, h, grid_spacing):
            self.canvas.create_line(0, y, w, y, fill=color, dash=(2, 4))
    
    def _draw_aa_line(self, x0, y0, x1, y1, color):
        """Desenha linha com anti-aliasing."""
        r = int(color[1:3], 16)
        g = int(color[3:5], 16)
        b = int(color[5:7], 16)
        
        bg_r = int(self.colors['canvas_bg'][1:3], 16)
        bg_g = int(self.colors['canvas_bg'][3:5], 16)
        bg_b = int(self.colors['canvas_bg'][5:7], 16)
        
        def plot(x, y, brightness):
            if brightness < 0.01:
                return
            
            br = int(bg_r + (r - bg_r) * brightness)
            bg = int(bg_g + (g - bg_g) * brightness)
            bb = int(bg_b + (b - bg_b) * brightness)
            
            pixel_color = f'#{br:02x}{bg:02x}{bb:02x}'
            self.canvas.create_rectangle(x, y, x + 1, y + 1,
                                        fill=pixel_color, outline=pixel_color)
        
        xiaolin_wu_line(x0, y0, x1, y1, plot)
    
    # =========================================================================
    # Utilitários
    # =========================================================================
    
    def _update_object_list(self):
        self.object_listbox.delete(0, tk.END)
        for name in self.scene.get_object_names():
            self.object_listbox.insert(tk.END, name)
        
        if self.selected_object:
            names = self.scene.get_object_names()
            if self.selected_object in names:
                idx = names.index(self.selected_object)
                self.object_listbox.select_set(idx)
    
    def _assign_colors(self, names):
        color_list = ModernTheme.OBJECT_COLORS_DARK if self.dark_mode else ModernTheme.OBJECT_COLORS_LIGHT
        for name in names:
            if name not in self.object_colors:
                self.object_colors[name] = color_list[
                    self.color_index % len(color_list)
                ]
                self.color_index += 1
    
    def _update_info(self):
        if self.selected_object:
            mesh = self.scene.get_object(self.selected_object)
            if mesh:
                bbox = mesh.get_bounding_box()
                center = mesh.get_center()
                
                info = (f"Nome: {mesh.name}\n"
                        f"Vértices: {len(mesh.vertices)}\n"
                        f"Faces: {len(mesh.faces)}\n"
                        f"Centro: ({center[0]:.1f}, {center[1]:.1f})\n"
                        f"Tamanho: {bbox[2]-bbox[0]:.1f} × {bbox[3]-bbox[1]:.1f}")
                
                self.info_label.config(text=info)
                return
        
        self.info_label.config(text="Nenhum objeto selecionado")
    
    def _set_status(self, message, status_type='info'):
        """Atualiza status bar."""
        self.status_var.set(message)
        
        colors = {
            'success': self.colors['success'],
            'warning': self.colors['warning'],
            'error': self.colors['error'],
            'info': self.colors['accent']
        }
        
        color = colors.get(status_type, self.colors['accent'])
        self.status_indicator.delete('all')
        self.status_indicator.create_oval(0, 0, 10, 10, fill=color, outline='')


def main():
    root = tk.Tk()
    app = GraphicsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
    
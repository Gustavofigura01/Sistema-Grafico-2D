"""
Sistema de Viewport 2D
=======================
Transformação de coordenadas do mundo para tela e vice-versa.
Suporte a pan (arrastar) e zoom.
"""

from typing import Tuple, List, Optional
from dataclasses import dataclass


@dataclass
class Viewport:
    """
    Gerencia a transformação entre coordenadas do mundo e da tela.
    
    Coordenadas:
    - World: Sistema de coordenadas dos objetos
    - Screen: Sistema de coordenadas da tela (pixels)
    """
    
    # Janela do mundo (world window)
    world_xmin: float = 0
    world_ymin: float = 0
    world_xmax: float = 100
    world_ymax: float = 100
    
    # Viewport na tela (screen viewport)
    screen_width: int = 800
    screen_height: int = 600
    
    # Margem em pixels
    margin: int = 20
    
    def __post_init__(self):
        self._ensure_valid()
    
    def _ensure_valid(self):
        if self.world_xmax <= self.world_xmin:
            self.world_xmax = self.world_xmin + 1
        if self.world_ymax <= self.world_ymin:
            self.world_ymax = self.world_ymin + 1
    
    @property
    def world_width(self) -> float:
        return self.world_xmax - self.world_xmin
    
    @property
    def world_height(self) -> float:
        return self.world_ymax - self.world_ymin
    
    @property
    def effective_screen_width(self) -> int:
        return self.screen_width - 2 * self.margin
    
    @property
    def effective_screen_height(self) -> int:
        return self.screen_height - 2 * self.margin
    
    @property
    def scale_x(self) -> float:
        return self.effective_screen_width / self.world_width
    
    @property
    def scale_y(self) -> float:
        return self.effective_screen_height / self.world_height
    
    @property
    def uniform_scale(self) -> float:
        return min(self.scale_x, self.scale_y)
    
    def world_to_screen(self, wx: float, wy: float, 
                        keep_aspect: bool = True) -> Tuple[float, float]:
        """Converte coordenadas do mundo para tela."""
        if keep_aspect:
            scale = self.uniform_scale
            offset_x = (self.effective_screen_width - self.world_width * scale) / 2
            offset_y = (self.effective_screen_height - self.world_height * scale) / 2
            
            sx = self.margin + offset_x + (wx - self.world_xmin) * scale
            sy = self.margin + offset_y + (self.world_ymax - wy) * scale
        else:
            sx = self.margin + (wx - self.world_xmin) * self.scale_x
            sy = self.margin + (self.world_ymax - wy) * self.scale_y
        
        return (sx, sy)
    
    def screen_to_world(self, sx: float, sy: float,
                        keep_aspect: bool = True) -> Tuple[float, float]:
        """Converte coordenadas da tela para mundo."""
        if keep_aspect:
            scale = self.uniform_scale
            offset_x = (self.effective_screen_width - self.world_width * scale) / 2
            offset_y = (self.effective_screen_height - self.world_height * scale) / 2
            
            wx = self.world_xmin + (sx - self.margin - offset_x) / scale
            wy = self.world_ymax - (sy - self.margin - offset_y) / scale
        else:
            wx = self.world_xmin + (sx - self.margin) / self.scale_x
            wy = self.world_ymax - (sy - self.margin) / self.scale_y
        
        return (wx, wy)
    
    def transform_line(self, x1: float, y1: float, x2: float, y2: float) -> Tuple[float, float, float, float]:
        """Transforma uma linha do mundo para tela."""
        sx1, sy1 = self.world_to_screen(x1, y1)
        sx2, sy2 = self.world_to_screen(x2, y2)
        return (sx1, sy1, sx2, sy2)
    
    def transform_points(self, points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """Transforma uma lista de pontos do mundo para tela."""
        return [self.world_to_screen(x, y) for x, y in points]
    
    # =========================================================================
    # Controles de Navegação
    # =========================================================================
    
    def pan(self, dx_screen: float, dy_screen: float):
        """Move a janela do mundo (pan)."""
        scale = self.uniform_scale
        dx_world = -dx_screen / scale
        dy_world = dy_screen / scale
        
        self.world_xmin += dx_world
        self.world_xmax += dx_world
        self.world_ymin += dy_world
        self.world_ymax += dy_world
    
    def zoom(self, factor: float, center_sx: Optional[float] = None, 
             center_sy: Optional[float] = None):
        """Aplica zoom na viewport."""
        if factor <= 0:
            return
        
        if center_sx is None or center_sy is None:
            center_wx = (self.world_xmin + self.world_xmax) / 2
            center_wy = (self.world_ymin + self.world_ymax) / 2
        else:
            center_wx, center_wy = self.screen_to_world(center_sx, center_sy)
        
        new_width = self.world_width / factor
        new_height = self.world_height / factor
        
        self.world_xmin = center_wx - new_width / 2
        self.world_xmax = center_wx + new_width / 2
        self.world_ymin = center_wy - new_height / 2
        self.world_ymax = center_wy + new_height / 2
    
    def zoom_in(self, factor: float = 1.2):
        self.zoom(factor)
    
    def zoom_out(self, factor: float = 1.2):
        self.zoom(1 / factor)
    
    def fit_to_bounds(self, xmin: float, ymin: float, xmax: float, ymax: float,
                      padding: float = 0.1):
        """Ajusta a viewport para mostrar uma região."""
        width = xmax - xmin
        height = ymax - ymin
        
        pad_x = width * padding if width > 0 else 10
        pad_y = height * padding if height > 0 else 10
        
        self.world_xmin = xmin - pad_x
        self.world_xmax = xmax + pad_x
        self.world_ymin = ymin - pad_y
        self.world_ymax = ymax + pad_y
        
        self._ensure_valid()
    
    def reset(self, xmin: float = 0, ymin: float = 0, 
              xmax: float = 100, ymax: float = 100):
        self.world_xmin = xmin
        self.world_ymin = ymin
        self.world_xmax = xmax
        self.world_ymax = ymax
        self._ensure_valid()
    
    def set_screen_size(self, width: int, height: int):
        self.screen_width = width
        self.screen_height = height
    
    def get_world_bounds(self) -> Tuple[float, float, float, float]:
        return (self.world_xmin, self.world_ymin, 
                self.world_xmax, self.world_ymax)


if __name__ == "__main__":
    print("=== Teste do Viewport ===\n")
    
    vp = Viewport(world_xmin=0, world_ymin=0, world_xmax=100, world_ymax=100,
                  screen_width=800, screen_height=600)
    
    print(f"Viewport: {vp}")
    
    pontos = [(0, 0), (50, 50), (100, 100)]
    print("\nConversão World -> Screen:")
    for wx, wy in pontos:
        sx, sy = vp.world_to_screen(wx, wy)
        print(f"  ({wx}, {wy}) -> ({sx:.1f}, {sy:.1f})")
    
    print("\n=== Teste concluído ===")

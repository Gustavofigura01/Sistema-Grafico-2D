"""
Clipping e Rasterização Anti-Aliased
=====================================
Implementação de:
- Clipping de linhas (Cohen-Sutherland)
- Rasterização com anti-aliasing (Xiaolin Wu)
"""

from typing import List, Tuple, Optional, Callable
import math


# =============================================================================
# Cohen-Sutherland Line Clipping
# =============================================================================

# Códigos de região
INSIDE = 0  # 0000
LEFT = 1    # 0001
RIGHT = 2   # 0010
BOTTOM = 4  # 0100
TOP = 8     # 1000


def compute_outcode(x: float, y: float, 
                    xmin: float, ymin: float, 
                    xmax: float, ymax: float) -> int:
    """Calcula o código de região de um ponto."""
    code = INSIDE
    
    if x < xmin:
        code |= LEFT
    elif x > xmax:
        code |= RIGHT
    
    if y < ymin:
        code |= BOTTOM
    elif y > ymax:
        code |= TOP
    
    return code


def cohen_sutherland_clip(x0: float, y0: float, x1: float, y1: float,
                          xmin: float, ymin: float, 
                          xmax: float, ymax: float) -> Optional[Tuple[float, float, float, float]]:
    """
    Algoritmo de Cohen-Sutherland para clipping de linhas.
    
    Args:
        x0, y0, x1, y1: Coordenadas da linha
        xmin, ymin, xmax, ymax: Limites da janela de clipping
        
    Returns:
        (x0, y0, x1, y1) da linha clipada, ou None se totalmente fora
    """
    outcode0 = compute_outcode(x0, y0, xmin, ymin, xmax, ymax)
    outcode1 = compute_outcode(x1, y1, xmin, ymin, xmax, ymax)
    
    accept = False
    
    while True:
        if outcode0 == 0 and outcode1 == 0:
            # Ambos pontos dentro - aceitar
            accept = True
            break
        elif outcode0 & outcode1:
            # Ambos pontos fora do mesmo lado - rejeitar
            break
        else:
            # Linha precisa ser clipada
            x, y = 0.0, 0.0
            
            # Escolher ponto fora da janela
            outcode_out = outcode0 if outcode0 else outcode1
            
            # Encontrar interseção
            if outcode_out & TOP:
                x = x0 + (x1 - x0) * (ymax - y0) / (y1 - y0)
                y = ymax
            elif outcode_out & BOTTOM:
                x = x0 + (x1 - x0) * (ymin - y0) / (y1 - y0)
                y = ymin
            elif outcode_out & RIGHT:
                y = y0 + (y1 - y0) * (xmax - x0) / (x1 - x0)
                x = xmax
            elif outcode_out & LEFT:
                y = y0 + (y1 - y0) * (xmin - x0) / (x1 - x0)
                x = xmin
            
            # Atualizar ponto
            if outcode_out == outcode0:
                x0, y0 = x, y
                outcode0 = compute_outcode(x0, y0, xmin, ymin, xmax, ymax)
            else:
                x1, y1 = x, y
                outcode1 = compute_outcode(x1, y1, xmin, ymin, xmax, ymax)
    
    if accept:
        return (x0, y0, x1, y1)
    return None


# =============================================================================
# Xiaolin Wu Line Algorithm (Anti-Aliased)
# =============================================================================

def fpart(x: float) -> float:
    """Retorna a parte fracionária de x."""
    return x - math.floor(x)


def rfpart(x: float) -> float:
    """Retorna 1 - parte fracionária de x."""
    return 1 - fpart(x)


def xiaolin_wu_line(x0: float, y0: float, x1: float, y1: float,
                    plot_func: Callable[[int, int, float], None]):
    """
    Algoritmo de Xiaolin Wu para desenhar linhas anti-aliased.
    
    Args:
        x0, y0, x1, y1: Coordenadas da linha
        plot_func: Função para plotar pixel - plot_func(x, y, brightness)
                   brightness varia de 0.0 (transparente) a 1.0 (opaco)
    """
    steep = abs(y1 - y0) > abs(x1 - x0)
    
    if steep:
        x0, y0 = y0, x0
        x1, y1 = y1, x1
    
    if x0 > x1:
        x0, x1 = x1, x0
        y0, y1 = y1, y0
    
    dx = x1 - x0
    dy = y1 - y0
    
    if dx == 0:
        gradient = 1.0
    else:
        gradient = dy / dx
    
    # Primeiro endpoint
    xend = round(x0)
    yend = y0 + gradient * (xend - x0)
    xgap = rfpart(x0 + 0.5)
    xpxl1 = int(xend)
    ypxl1 = int(math.floor(yend))
    
    if steep:
        plot_func(ypxl1, xpxl1, rfpart(yend) * xgap)
        plot_func(ypxl1 + 1, xpxl1, fpart(yend) * xgap)
    else:
        plot_func(xpxl1, ypxl1, rfpart(yend) * xgap)
        plot_func(xpxl1, ypxl1 + 1, fpart(yend) * xgap)
    
    intery = yend + gradient
    
    # Segundo endpoint
    xend = round(x1)
    yend = y1 + gradient * (xend - x1)
    xgap = fpart(x1 + 0.5)
    xpxl2 = int(xend)
    ypxl2 = int(math.floor(yend))
    
    if steep:
        plot_func(ypxl2, xpxl2, rfpart(yend) * xgap)
        plot_func(ypxl2 + 1, xpxl2, fpart(yend) * xgap)
    else:
        plot_func(xpxl2, ypxl2, rfpart(yend) * xgap)
        plot_func(xpxl2, ypxl2 + 1, fpart(yend) * xgap)
    
    # Loop principal
    if steep:
        for x in range(xpxl1 + 1, xpxl2):
            plot_func(int(math.floor(intery)), x, rfpart(intery))
            plot_func(int(math.floor(intery)) + 1, x, fpart(intery))
            intery += gradient
    else:
        for x in range(xpxl1 + 1, xpxl2):
            plot_func(x, int(math.floor(intery)), rfpart(intery))
            plot_func(x, int(math.floor(intery)) + 1, fpart(intery))
            intery += gradient


# =============================================================================
# Combinação: Clipping + Xiaolin Wu
# =============================================================================

def clip_and_draw_line(x0: float, y0: float, x1: float, y1: float,
                       xmin: float, ymin: float, xmax: float, ymax: float,
                       plot_func: Callable[[int, int, float], None]) -> bool:
    """
    Faz clipping da linha e desenha com anti-aliasing.
    
    Args:
        x0, y0, x1, y1: Coordenadas da linha (mundo ou tela)
        xmin, ymin, xmax, ymax: Limites de clipping
        plot_func: Função para plotar pixel
        
    Returns:
        True se a linha foi desenhada (pelo menos parcialmente visível)
    """
    # Aplicar clipping
    result = cohen_sutherland_clip(x0, y0, x1, y1, xmin, ymin, xmax, ymax)
    
    if result is None:
        return False
    
    # Desenhar linha clipada com anti-aliasing
    cx0, cy0, cx1, cy1 = result
    xiaolin_wu_line(cx0, cy0, cx1, cy1, plot_func)
    
    return True


# =============================================================================
# Classe para Gerenciar Buffer de Pixels
# =============================================================================

class PixelBuffer:
    """
    Buffer de pixels para acumular desenhos anti-aliased.
    Útil para combinar múltiplas linhas antes de renderizar.
    """
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        # Buffer armazena intensidade (0.0 a 1.0) por pixel
        self.buffer: dict[Tuple[int, int], float] = {}
    
    def plot(self, x: int, y: int, brightness: float):
        """
        Plota um pixel com determinada intensidade.
        Acumula se já existir um valor.
        """
        if 0 <= x < self.width and 0 <= y < self.height:
            key = (x, y)
            if key in self.buffer:
                # Combinar intensidades (blend)
                self.buffer[key] = min(1.0, self.buffer[key] + brightness * (1 - self.buffer[key]))
            else:
                self.buffer[key] = brightness
    
    def clear(self):
        """Limpa o buffer."""
        self.buffer.clear()
    
    def get_pixels(self) -> List[Tuple[int, int, float]]:
        """Retorna todos os pixels como lista de (x, y, intensidade)."""
        return [(x, y, b) for (x, y), b in self.buffer.items()]
    
    def get_pixel(self, x: int, y: int) -> float:
        """Retorna a intensidade de um pixel."""
        return self.buffer.get((x, y), 0.0)


# =============================================================================
# Clipping de Polígonos (Sutherland-Hodgman) - Bônus
# =============================================================================

def sutherland_hodgman_clip(polygon: List[Tuple[float, float]],
                            xmin: float, ymin: float,
                            xmax: float, ymax: float) -> List[Tuple[float, float]]:
    """
    Algoritmo de Sutherland-Hodgman para clipping de polígonos.
    
    Args:
        polygon: Lista de vértices do polígono
        xmin, ymin, xmax, ymax: Limites de clipping
        
    Returns:
        Lista de vértices do polígono clipado
    """
    def clip_edge(polygon: List[Tuple[float, float]], 
                  x1: float, y1: float, x2: float, y2: float) -> List[Tuple[float, float]]:
        """Clipa polígono contra uma aresta."""
        if not polygon:
            return []
        
        def inside(p: Tuple[float, float]) -> bool:
            return (x2 - x1) * (p[1] - y1) > (y2 - y1) * (p[0] - x1)
        
        def intersection(p1: Tuple[float, float], p2: Tuple[float, float]) -> Tuple[float, float]:
            dc = (x1 - x2, y1 - y2)
            dp = (p1[0] - p2[0], p1[1] - p2[1])
            n1 = (x1 - p1[0]) * dc[1] - (y1 - p1[1]) * dc[0]
            n2 = dp[0] * dc[1] - dp[1] * dc[0]
            if n2 == 0:
                return p1
            t = n1 / n2
            return (p1[0] + t * dp[0], p1[1] + t * dp[1])
        
        output = []
        for i in range(len(polygon)):
            current = polygon[i]
            next_v = polygon[(i + 1) % len(polygon)]
            
            if inside(current):
                if inside(next_v):
                    output.append(next_v)
                else:
                    output.append(intersection(current, next_v))
            elif inside(next_v):
                output.append(intersection(current, next_v))
                output.append(next_v)
        
        return output
    
    # Clipar contra cada aresta da janela
    result = polygon
    
    # Left edge
    result = clip_edge(result, xmin, ymin, xmin, ymax)
    # Top edge
    result = clip_edge(result, xmin, ymax, xmax, ymax)
    # Right edge
    result = clip_edge(result, xmax, ymax, xmax, ymin)
    # Bottom edge
    result = clip_edge(result, xmax, ymin, xmin, ymin)
    
    return result


# =============================================================================
# Testes
# =============================================================================

if __name__ == "__main__":
    print("=== Teste de Clipping e Xiaolin Wu ===\n")
    
    # Janela de clipping
    xmin, ymin, xmax, ymax = 0, 0, 100, 100
    
    print(f"Janela de clipping: [{xmin}, {ymin}] - [{xmax}, {ymax}]")
    
    # Teste Cohen-Sutherland
    print("\n--- Cohen-Sutherland ---")
    
    linhas_teste = [
        (50, 50, 80, 80, "Dentro"),
        (-10, 50, 50, 50, "Parcial esquerda"),
        (50, 50, 150, 50, "Parcial direita"),
        (-10, -10, 110, 110, "Diagonal através"),
        (110, 110, 120, 120, "Totalmente fora"),
        (0, 0, 100, 100, "Canto a canto"),
    ]
    
    for x0, y0, x1, y1, desc in linhas_teste:
        result = cohen_sutherland_clip(x0, y0, x1, y1, xmin, ymin, xmax, ymax)
        if result:
            cx0, cy0, cx1, cy1 = result
            print(f"  {desc}: ({x0},{y0})-({x1},{y1}) -> ({cx0:.1f},{cy0:.1f})-({cx1:.1f},{cy1:.1f})")
        else:
            print(f"  {desc}: ({x0},{y0})-({x1},{y1}) -> REJEITADA")
    
    # Teste Xiaolin Wu
    print("\n--- Xiaolin Wu ---")
    
    buffer = PixelBuffer(20, 20)
    
    xiaolin_wu_line(2, 2, 18, 15, buffer.plot)
    
    pixels = buffer.get_pixels()
    print(f"  Linha (2,2)-(18,15): {len(pixels)} pixels desenhados")
    
    # Mostrar alguns pixels
    print("  Primeiros 10 pixels (x, y, intensidade):")
    for x, y, b in sorted(pixels)[:10]:
        print(f"    ({x}, {y}): {b:.3f}")
    
    # Teste combinado
    print("\n--- Clipping + Xiaolin Wu ---")
    
    buffer.clear()
    
    # Linha que precisa de clipping
    result = clip_and_draw_line(-5, 10, 25, 10, 0, 0, 20, 20, buffer.plot)
    print(f"  Linha (-5,10)-(25,10) clipada para [0,0,20,20]: {'Desenhada' if result else 'Rejeitada'}")
    print(f"  Pixels: {len(buffer.get_pixels())}")
    
    # Teste Sutherland-Hodgman
    print("\n--- Sutherland-Hodgman (Polígono) ---")
    
    polygon = [(-10, 50), (50, 110), (110, 50), (50, -10)]
    clipped = sutherland_hodgman_clip(polygon, 0, 0, 100, 100)
    
    print(f"  Original: {polygon}")
    print(f"  Clipado: {[(round(x, 1), round(y, 1)) for x, y in clipped]}")
    
    print("\n=== Testes concluídos ===")

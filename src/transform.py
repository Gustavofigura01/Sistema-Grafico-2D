"""
Sistema de Transformações 2D
=============================
Implementação completa de transformações geométricas 2D
usando matrizes homogêneas 3x3.
"""

import math
from typing import List, Tuple, Optional
from dataclasses import dataclass
import numpy as np

from half_edge import HalfEdgeMesh, Vertex


@dataclass
class Transform2D:
    """
    Representa uma transformação 2D usando matriz homogênea 3x3.
    
    Formato da matriz:
    | a  b  tx |
    | c  d  ty |
    | 0  0  1  |
    """
    
    matrix: np.ndarray
    
    def __init__(self, matrix: Optional[np.ndarray] = None):
        if matrix is None:
            self.matrix = np.eye(3)
        else:
            self.matrix = np.array(matrix, dtype=float)
    
    @staticmethod
    def identity() -> 'Transform2D':
        """Retorna a transformação identidade."""
        return Transform2D(np.eye(3))
    
    @staticmethod
    def translation(tx: float, ty: float) -> 'Transform2D':
        """
        Cria uma transformação de translação.
        
        Args:
            tx: Deslocamento em X
            ty: Deslocamento em Y
        """
        matrix = np.array([
            [1, 0, tx],
            [0, 1, ty],
            [0, 0, 1]
        ], dtype=float)
        return Transform2D(matrix)
    
    @staticmethod
    def scale(sx: float, sy: Optional[float] = None) -> 'Transform2D':
        """
        Cria uma transformação de escala.
        
        Args:
            sx: Fator de escala em X
            sy: Fator de escala em Y (se None, usa sx para escala uniforme)
        """
        if sy is None:
            sy = sx
        
        matrix = np.array([
            [sx, 0, 0],
            [0, sy, 0],
            [0, 0, 1]
        ], dtype=float)
        return Transform2D(matrix)
    
    @staticmethod
    def rotation(angle: float, degrees: bool = True) -> 'Transform2D':
        """
        Cria uma transformação de rotação.
        
        Args:
            angle: Ângulo de rotação
            degrees: Se True, angle está em graus; se False, em radianos
        """
        if degrees:
            angle = math.radians(angle)
        
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        
        matrix = np.array([
            [cos_a, -sin_a, 0],
            [sin_a, cos_a, 0],
            [0, 0, 1]
        ], dtype=float)
        return Transform2D(matrix)
    
    @staticmethod
    def shear(shx: float = 0, shy: float = 0) -> 'Transform2D':
        """
        Cria uma transformação de cisalhamento.
        
        Args:
            shx: Fator de cisalhamento em X (inclina na direção X)
            shy: Fator de cisalhamento em Y (inclina na direção Y)
        """
        matrix = np.array([
            [1, shx, 0],
            [shy, 1, 0],
            [0, 0, 1]
        ], dtype=float)
        return Transform2D(matrix)
    
    @staticmethod
    def shear_x(shx: float) -> 'Transform2D':
        """Cisalhamento apenas em X."""
        return Transform2D.shear(shx=shx, shy=0)
    
    @staticmethod
    def shear_y(shy: float) -> 'Transform2D':
        """Cisalhamento apenas em Y."""
        return Transform2D.shear(shx=0, shy=shy)
    
    @staticmethod
    def reflection_x() -> 'Transform2D':
        """Reflexão em torno do eixo X."""
        return Transform2D.scale(1, -1)
    
    @staticmethod
    def reflection_y() -> 'Transform2D':
        """Reflexão em torno do eixo Y."""
        return Transform2D.scale(-1, 1)
    
    @staticmethod
    def reflection_origin() -> 'Transform2D':
        """Reflexão em torno da origem."""
        return Transform2D.scale(-1, -1)
    
    def compose(self, other: 'Transform2D') -> 'Transform2D':
        """
        Compõe esta transformação com outra.
        Retorna: self * other (other é aplicada primeiro)
        """
        return Transform2D(self.matrix @ other.matrix)
    
    def then(self, other: 'Transform2D') -> 'Transform2D':
        """
        Encadeia transformações (self aplicada primeiro, depois other).
        Retorna: other * self
        """
        return Transform2D(other.matrix @ self.matrix)
    
    def inverse(self) -> 'Transform2D':
        """Retorna a transformação inversa."""
        return Transform2D(np.linalg.inv(self.matrix))
    
    def apply_to_point(self, x: float, y: float) -> Tuple[float, float]:
        """Aplica a transformação a um ponto."""
        point = np.array([x, y, 1])
        result = self.matrix @ point
        return (result[0], result[1])
    
    def apply_to_points(self, points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """Aplica a transformação a uma lista de pontos."""
        return [self.apply_to_point(x, y) for x, y in points]
    
    def __matmul__(self, other: 'Transform2D') -> 'Transform2D':
        """Operador @ para composição de transformações."""
        return self.compose(other)
    
    def __repr__(self):
        return f"Transform2D(\n{self.matrix}\n)"


# =============================================================================
# Funções para Transformação com Pivô
# =============================================================================

def rotation_around_point(angle: float, cx: float, cy: float, 
                          degrees: bool = True) -> Transform2D:
    """
    Cria rotação em torno de um ponto arbitrário.
    
    Args:
        angle: Ângulo de rotação
        cx, cy: Centro de rotação
        degrees: Se True, angle está em graus
    """
    # 1. Translada para origem
    t1 = Transform2D.translation(-cx, -cy)
    # 2. Rotaciona
    r = Transform2D.rotation(angle, degrees)
    # 3. Translada de volta
    t2 = Transform2D.translation(cx, cy)
    
    return t2 @ r @ t1


def scale_around_point(sx: float, sy: float, cx: float, cy: float) -> Transform2D:
    """
    Cria escala em torno de um ponto arbitrário.
    
    Args:
        sx, sy: Fatores de escala
        cx, cy: Centro de escala
    """
    t1 = Transform2D.translation(-cx, -cy)
    s = Transform2D.scale(sx, sy)
    t2 = Transform2D.translation(cx, cy)
    
    return t2 @ s @ t1


def shear_around_point(shx: float, shy: float, cx: float, cy: float) -> Transform2D:
    """
    Cria cisalhamento em torno de um ponto arbitrário.
    
    Args:
        shx, shy: Fatores de cisalhamento
        cx, cy: Centro de cisalhamento
    """
    t1 = Transform2D.translation(-cx, -cy)
    sh = Transform2D.shear(shx, shy)
    t2 = Transform2D.translation(cx, cy)
    
    return t2 @ sh @ t1


# =============================================================================
# Funções para Aplicar Transformações em Meshes
# =============================================================================

def apply_transform_to_mesh(mesh: HalfEdgeMesh, transform: Transform2D) -> None:
    """
    Aplica uma transformação a todos os vértices de uma mesh.
    Modifica a mesh in-place.
    
    Args:
        mesh: Mesh a ser transformada
        transform: Transformação a aplicar
    """
    for vertex in mesh.vertices:
        new_x, new_y = transform.apply_to_point(vertex.x, vertex.y)
        vertex.x = new_x
        vertex.y = new_y


def translate_mesh(mesh: HalfEdgeMesh, tx: float, ty: float) -> None:
    """Translada a mesh."""
    transform = Transform2D.translation(tx, ty)
    apply_transform_to_mesh(mesh, transform)


def scale_mesh(mesh: HalfEdgeMesh, sx: float, sy: Optional[float] = None, 
               center: bool = True) -> None:
    """
    Escala a mesh.
    
    Args:
        mesh: Mesh a escalar
        sx, sy: Fatores de escala
        center: Se True, escala em torno do centro da mesh
    """
    if sy is None:
        sy = sx
    
    if center:
        cx, cy = mesh.get_center()
        transform = scale_around_point(sx, sy, cx, cy)
    else:
        transform = Transform2D.scale(sx, sy)
    
    apply_transform_to_mesh(mesh, transform)


def rotate_mesh(mesh: HalfEdgeMesh, angle: float, degrees: bool = True, 
                center: bool = True) -> None:
    """
    Rotaciona a mesh.
    
    Args:
        mesh: Mesh a rotacionar
        angle: Ângulo de rotação
        degrees: Se True, angle está em graus
        center: Se True, rotaciona em torno do centro da mesh
    """
    if center:
        cx, cy = mesh.get_center()
        transform = rotation_around_point(angle, cx, cy, degrees)
    else:
        transform = Transform2D.rotation(angle, degrees)
    
    apply_transform_to_mesh(mesh, transform)


def shear_mesh(mesh: HalfEdgeMesh, shx: float = 0, shy: float = 0, 
               center: bool = True) -> None:
    """
    Aplica cisalhamento à mesh.
    
    Args:
        mesh: Mesh a cisalhar
        shx: Fator de cisalhamento em X
        shy: Fator de cisalhamento em Y
        center: Se True, cisalha em torno do centro da mesh
    """
    if center:
        cx, cy = mesh.get_center()
        transform = shear_around_point(shx, shy, cx, cy)
    else:
        transform = Transform2D.shear(shx, shy)
    
    apply_transform_to_mesh(mesh, transform)


def transform_mesh_around_point(mesh: HalfEdgeMesh, transform: Transform2D,
                                 px: float, py: float) -> None:
    """
    Aplica transformação em torno de um ponto específico.
    
    Args:
        mesh: Mesh a transformar
        transform: Transformação base (sem translação)
        px, py: Ponto pivô
    """
    t1 = Transform2D.translation(-px, -py)
    t2 = Transform2D.translation(px, py)
    
    full_transform = t2 @ transform @ t1
    apply_transform_to_mesh(mesh, full_transform)


# =============================================================================
# Classe para Gerenciar Transformações de um Objeto
# =============================================================================

class TransformStack:
    """
    Pilha de transformações para um objeto.
    Permite acumular e desfazer transformações.
    """
    
    def __init__(self):
        self.transforms: List[Transform2D] = []
        self._cached_combined: Optional[Transform2D] = None
    
    def push(self, transform: Transform2D) -> None:
        """Adiciona uma transformação à pilha."""
        self.transforms.append(transform)
        self._cached_combined = None
    
    def pop(self) -> Optional[Transform2D]:
        """Remove e retorna a última transformação."""
        if self.transforms:
            self._cached_combined = None
            return self.transforms.pop()
        return None
    
    def clear(self) -> None:
        """Limpa todas as transformações."""
        self.transforms.clear()
        self._cached_combined = None
    
    def get_combined(self) -> Transform2D:
        """Retorna a transformação combinada de toda a pilha."""
        if self._cached_combined is not None:
            return self._cached_combined
        
        result = Transform2D.identity()
        for t in self.transforms:
            result = t @ result
        
        self._cached_combined = result
        return result
    
    def apply_to_mesh(self, mesh: HalfEdgeMesh) -> None:
        """Aplica todas as transformações acumuladas à mesh."""
        apply_transform_to_mesh(mesh, self.get_combined())
    
    def __len__(self):
        return len(self.transforms)


# =============================================================================
# Testes
# =============================================================================

if __name__ == "__main__":
    print("=== Teste do Sistema de Transformações 2D ===\n")
    
    # Teste básico de transformações
    print("1. Testando transformações básicas em ponto (5, 5):")
    
    ponto = (5, 5)
    
    # Translação
    t = Transform2D.translation(10, 20)
    resultado = t.apply_to_point(*ponto)
    print(f"   Translação (10, 20): {ponto} -> {resultado}")
    
    # Escala
    s = Transform2D.scale(2, 3)
    resultado = s.apply_to_point(*ponto)
    print(f"   Escala (2, 3): {ponto} -> {resultado}")
    
    # Rotação 90°
    r = Transform2D.rotation(90)
    resultado = r.apply_to_point(*ponto)
    print(f"   Rotação 90°: {ponto} -> ({resultado[0]:.2f}, {resultado[1]:.2f})")
    
    # Cisalhamento
    sh = Transform2D.shear(0.5, 0)
    resultado = sh.apply_to_point(*ponto)
    print(f"   Cisalhamento X (0.5): {ponto} -> {resultado}")
    
    # Teste de composição
    print("\n2. Testando composição de transformações:")
    
    # Translação + Rotação
    t = Transform2D.translation(10, 0)
    r = Transform2D.rotation(45)
    composta = r @ t  # Primeiro translada, depois rotaciona
    
    ponto = (0, 0)
    resultado = composta.apply_to_point(*ponto)
    print(f"   (0,0) + T(10,0) + R(45°) = ({resultado[0]:.2f}, {resultado[1]:.2f})")
    
    # Teste com mesh
    print("\n3. Testando transformações em mesh:")
    
    from half_edge import create_rectangle
    
    rect = create_rectangle(0, 0, 10, 10, "retangulo_teste")
    print(f"   Original: {[(v.x, v.y) for v in rect.vertices]}")
    print(f"   Centro: {rect.get_center()}")
    
    # Translação
    translate_mesh(rect, 5, 5)
    print(f"   Após T(5,5): {[(v.x, v.y) for v in rect.vertices]}")
    
    # Rotação em torno do centro
    rotate_mesh(rect, 45, center=True)
    print(f"   Após R(45°): {[(round(v.x, 2), round(v.y, 2)) for v in rect.vertices]}")
    
    # Escala
    rect2 = create_rectangle(0, 0, 10, 10, "retangulo_escala")
    scale_mesh(rect2, 2, 2, center=True)
    print(f"\n   Escala 2x (centro): {[(v.x, v.y) for v in rect2.vertices]}")
    
    # Cisalhamento
    rect3 = create_rectangle(0, 0, 10, 10, "retangulo_cisalhamento")
    shear_mesh(rect3, 0.5, 0, center=True)
    print(f"   Cisalhamento X=0.5: {[(round(v.x, 2), round(v.y, 2)) for v in rect3.vertices]}")
    
    # Teste de pilha de transformações
    print("\n4. Testando pilha de transformações:")
    
    stack = TransformStack()
    stack.push(Transform2D.translation(10, 10))
    stack.push(Transform2D.scale(2, 2))
    stack.push(Transform2D.rotation(45))
    
    print(f"   Pilha com {len(stack)} transformações")
    
    combined = stack.get_combined()
    resultado = combined.apply_to_point(0, 0)
    print(f"   (0,0) após todas: ({resultado[0]:.2f}, {resultado[1]:.2f})")
    
    stack.pop()
    resultado = stack.get_combined().apply_to_point(0, 0)
    print(f"   (0,0) após pop: ({resultado[0]:.2f}, {resultado[1]:.2f})")
    
    # Teste de inversa
    print("\n5. Testando transformação inversa:")
    
    t = Transform2D.translation(10, 20)
    t_inv = t.inverse()
    
    ponto = (15, 25)
    p1 = t.apply_to_point(*ponto)
    p2 = t_inv.apply_to_point(*p1)
    print(f"   Original: {ponto}")
    print(f"   Após T: {p1}")
    print(f"   Após T⁻¹: ({round(p2[0])}, {round(p2[1])})")
    
    print("\n=== Testes concluídos ===")

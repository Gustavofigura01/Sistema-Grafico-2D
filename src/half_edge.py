"""
Estrutura de Dados Half-Edge para Malhas 2D
============================================
Implementação completa da estrutura Half-Edge para representação
e manipulação eficiente de objetos poligonais 2D.
"""

from __future__ import annotations
from typing import Optional, List, Generator
from dataclasses import dataclass, field


@dataclass
class Vertex:
    """Representa um vértice na malha."""
    x: float
    y: float
    id: int = -1
    half_edge: Optional[HalfEdge] = field(default=None, repr=False)
    
    def coords(self) -> tuple[float, float]:
        """Retorna as coordenadas como tupla."""
        return (self.x, self.y)
    
    def set_coords(self, x: float, y: float) -> None:
        """Define novas coordenadas."""
        self.x = x
        self.y = y
    
    def outgoing_half_edges(self) -> Generator[HalfEdge, None, None]:
        """Itera sobre todas as half-edges que saem deste vértice."""
        if self.half_edge is None:
            return
        
        start = self.half_edge
        current = start
        while True:
            yield current
            if current.twin is None:
                break
            current = current.twin.next
            if current is None or current == start:
                break
    
    def adjacent_vertices(self) -> Generator[Vertex, None, None]:
        """Itera sobre todos os vértices adjacentes."""
        for he in self.outgoing_half_edges():
            if he.twin and he.twin.origin:
                yield he.twin.origin
            elif he.next and he.next.origin:
                yield he.next.origin
    
    def __hash__(self):
        return hash(self.id)


@dataclass
class HalfEdge:
    """Representa uma meia-aresta na estrutura Half-Edge."""
    id: int = -1
    origin: Optional[Vertex] = field(default=None, repr=False)
    twin: Optional[HalfEdge] = field(default=None, repr=False)
    next: Optional[HalfEdge] = field(default=None, repr=False)
    prev: Optional[HalfEdge] = field(default=None, repr=False)
    face: Optional[Face] = field(default=None, repr=False)
    
    def destination(self) -> Optional[Vertex]:
        """Retorna o vértice de destino desta half-edge."""
        if self.next:
            return self.next.origin
        if self.twin:
            return self.twin.origin
        return None
    
    def vertices(self) -> tuple[Optional[Vertex], Optional[Vertex]]:
        """Retorna (origem, destino) da aresta."""
        return (self.origin, self.destination())
    
    def __hash__(self):
        return hash(self.id)


@dataclass
class Face:
    """Representa uma face (polígono) na malha."""
    id: int = -1
    half_edge: Optional[HalfEdge] = field(default=None, repr=False)
    
    def vertices(self) -> List[Vertex]:
        """Retorna todos os vértices da face em ordem."""
        if self.half_edge is None:
            return []
        
        vertices = []
        start = self.half_edge
        current = start
        while True:
            if current.origin:
                vertices.append(current.origin)
            current = current.next
            if current is None or current == start:
                break
        return vertices
    
    def half_edges(self) -> List[HalfEdge]:
        """Retorna todas as half-edges da face em ordem."""
        if self.half_edge is None:
            return []
        
        edges = []
        start = self.half_edge
        current = start
        while True:
            edges.append(current)
            current = current.next
            if current is None or current == start:
                break
        return edges
    
    def num_vertices(self) -> int:
        """Retorna o número de vértices da face."""
        return len(self.vertices())
    
    def __hash__(self):
        return hash(self.id)


class HalfEdgeMesh:
    """
    Malha 2D usando estrutura Half-Edge.
    Gerencia vértices, half-edges e faces de um objeto.
    """
    
    def __init__(self, name: str = "unnamed"):
        self.name = name
        self.vertices: List[Vertex] = []
        self.half_edges: List[HalfEdge] = []
        self.faces: List[Face] = []
        
        # Contadores para IDs únicos
        self._vertex_counter = 0
        self._half_edge_counter = 0
        self._face_counter = 0
        
        # Dicionário para encontrar twin edges rapidamente
        self._edge_map: dict[tuple[int, int], HalfEdge] = {}
    
    def add_vertex(self, x: float, y: float) -> Vertex:
        """Adiciona um novo vértice à malha."""
        vertex = Vertex(x=x, y=y, id=self._vertex_counter)
        self._vertex_counter += 1
        self.vertices.append(vertex)
        return vertex
    
    def add_face(self, vertex_indices: List[int]) -> Optional[Face]:
        """
        Adiciona uma face definida pelos índices dos vértices.
        Os índices devem estar em ordem anti-horária.
        """
        if len(vertex_indices) < 3:
            return None
        
        for idx in vertex_indices:
            if idx < 0 or idx >= len(self.vertices):
                raise ValueError(f"Índice de vértice inválido: {idx}")
        
        face = Face(id=self._face_counter)
        self._face_counter += 1
        
        new_half_edges: List[HalfEdge] = []
        
        for i in range(len(vertex_indices)):
            he = HalfEdge(id=self._half_edge_counter)
            self._half_edge_counter += 1
            he.origin = self.vertices[vertex_indices[i]]
            he.face = face
            
            if he.origin.half_edge is None:
                he.origin.half_edge = he
            
            new_half_edges.append(he)
            self.half_edges.append(he)
        
        n = len(new_half_edges)
        for i in range(n):
            new_half_edges[i].next = new_half_edges[(i + 1) % n]
            new_half_edges[i].prev = new_half_edges[(i - 1) % n]
        
        for he in new_half_edges:
            origin_id = he.origin.id
            dest_id = he.next.origin.id
            
            twin_key = (dest_id, origin_id)
            if twin_key in self._edge_map:
                twin = self._edge_map[twin_key]
                he.twin = twin
                twin.twin = he
            
            self._edge_map[(origin_id, dest_id)] = he
        
        face.half_edge = new_half_edges[0]
        self.faces.append(face)
        
        return face
    
    def add_line(self, v1_idx: int, v2_idx: int) -> tuple[HalfEdge, HalfEdge]:
        """
        Adiciona uma linha (aresta sem face) entre dois vértices.
        Retorna as duas half-edges (ida e volta).
        """
        if v1_idx < 0 or v1_idx >= len(self.vertices):
            raise ValueError(f"Índice de vértice inválido: {v1_idx}")
        if v2_idx < 0 or v2_idx >= len(self.vertices):
            raise ValueError(f"Índice de vértice inválido: {v2_idx}")
        
        v1 = self.vertices[v1_idx]
        v2 = self.vertices[v2_idx]
        
        he1 = HalfEdge(id=self._half_edge_counter)
        self._half_edge_counter += 1
        he2 = HalfEdge(id=self._half_edge_counter)
        self._half_edge_counter += 1
        
        he1.origin = v1
        he2.origin = v2
        he1.twin = he2
        he2.twin = he1
        
        if v1.half_edge is None:
            v1.half_edge = he1
        if v2.half_edge is None:
            v2.half_edge = he2
        
        self.half_edges.extend([he1, he2])
        
        self._edge_map[(v1.id, v2.id)] = he1
        self._edge_map[(v2.id, v1.id)] = he2
        
        return (he1, he2)
    
    def get_all_edges(self) -> List[tuple[Vertex, Vertex]]:
        """Retorna todas as arestas únicas da malha."""
        edges = []
        visited = set()
        
        for he in self.half_edges:
            if he.id in visited:
                continue
            
            origin = he.origin
            dest = he.destination()
            
            if origin and dest:
                edges.append((origin, dest))
                visited.add(he.id)
                if he.twin:
                    visited.add(he.twin.id)
        
        return edges
    
    def get_edge_coords(self) -> List[tuple[tuple[float, float], tuple[float, float]]]:
        """
        Retorna todas as arestas como pares de coordenadas.
        Formato: [((x1, y1), (x2, y2)), ...]
        """
        edges = self.get_all_edges()
        return [(v1.coords(), v2.coords()) for v1, v2 in edges]
    
    def get_bounding_box(self) -> tuple[float, float, float, float]:
        """Retorna (xmin, ymin, xmax, ymax)."""
        if not self.vertices:
            return (0, 0, 0, 0)
        
        xs = [v.x for v in self.vertices]
        ys = [v.y for v in self.vertices]
        
        return (min(xs), min(ys), max(xs), max(ys))
    
    def get_center(self) -> tuple[float, float]:
        """Retorna o centro geométrico da malha."""
        if not self.vertices:
            return (0, 0)
        
        cx = sum(v.x for v in self.vertices) / len(self.vertices)
        cy = sum(v.y for v in self.vertices) / len(self.vertices)
        
        return (cx, cy)
    
    def validate(self) -> List[str]:
        """Valida a consistência da estrutura Half-Edge."""
        errors = []
        
        for v in self.vertices:
            if v.half_edge and v.half_edge.origin != v:
                errors.append(f"Vértice {v.id}: half_edge não aponta de volta")
        
        for he in self.half_edges:
            if he.twin:
                if he.twin.twin != he:
                    errors.append(f"HalfEdge {he.id}: twin.twin != self")
            
            if he.next and he.next.prev != he:
                errors.append(f"HalfEdge {he.id}: next.prev != self")
            if he.prev and he.prev.next != he:
                errors.append(f"HalfEdge {he.id}: prev.next != self")
        
        for f in self.faces:
            if f.half_edge and f.half_edge.face != f:
                errors.append(f"Face {f.id}: half_edge.face != self")
        
        return errors
    
    def __repr__(self):
        return (f"HalfEdgeMesh(name='{self.name}', "
                f"vertices={len(self.vertices)}, "
                f"half_edges={len(self.half_edges)}, "
                f"faces={len(self.faces)})")


# =============================================================================
# Funções Utilitárias
# =============================================================================

def create_polygon(vertices: List[tuple[float, float]], name: str = "polygon") -> HalfEdgeMesh:
    """Cria uma malha a partir de uma lista de coordenadas."""
    mesh = HalfEdgeMesh(name)
    
    for x, y in vertices:
        mesh.add_vertex(x, y)
    
    if len(vertices) >= 3:
        mesh.add_face(list(range(len(vertices))))
    elif len(vertices) == 2:
        mesh.add_line(0, 1)
    
    return mesh


def create_rectangle(x: float, y: float, width: float, height: float, 
                     name: str = "rectangle") -> HalfEdgeMesh:
    """Cria um retângulo."""
    vertices = [
        (x, y),
        (x + width, y),
        (x + width, y + height),
        (x, y + height)
    ]
    return create_polygon(vertices, name)


def create_triangle(x1: float, y1: float, x2: float, y2: float, 
                    x3: float, y3: float, name: str = "triangle") -> HalfEdgeMesh:
    """Cria um triângulo."""
    return create_polygon([(x1, y1), (x2, y2), (x3, y3)], name)


if __name__ == "__main__":
    print("=== Teste da Estrutura Half-Edge ===\n")
    
    print("Criando quadrado...")
    quad = create_rectangle(0, 0, 10, 10, "quadrado")
    print(f"  {quad}")
    print(f"  Vértices: {[(v.x, v.y) for v in quad.vertices]}")
    print(f"  Centro: {quad.get_center()}")
    print(f"  BBox: {quad.get_bounding_box()}")
    
    erros = quad.validate()
    print(f"  Validação: {'OK' if not erros else erros}")
    
    print("\nCriando triângulo...")
    tri = create_triangle(0, 0, 5, 10, 10, 0, "triangulo")
    print(f"  {tri}")
    print(f"  Vértices da face: {[(v.x, v.y) for v in tri.faces[0].vertices()]}")
    print(f"  Arestas: {tri.get_edge_coords()}")
    
    print("\n=== Testes concluídos ===")

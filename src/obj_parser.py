"""
Parser Wavefront OBJ para Objetos 2D
=====================================
Implementação completa do parser para arquivos .obj
com suporte a múltiplos objetos no mesmo arquivo.
"""

from typing import List, Dict, Optional
from pathlib import Path
from half_edge import HalfEdgeMesh, Vertex


class OBJParser:
    """
    Parser para arquivos Wavefront OBJ.
    Suporta leitura de múltiplos objetos e conversão para Half-Edge.
    """
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Reseta o estado do parser."""
        self._vertices: List[tuple[float, float]] = []
        self._objects: Dict[str, dict] = {}
        self._current_object: str = "default"
        self._line_number: int = 0
    
    def parse_file(self, filepath: str) -> Dict[str, HalfEdgeMesh]:
        """
        Lê um arquivo OBJ e retorna um dicionário de meshes.
        
        Args:
            filepath: Caminho para o arquivo .obj
            
        Returns:
            Dict[str, HalfEdgeMesh]: Dicionário nome -> mesh
        """
        self.reset()
        
        path = Path(filepath)
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {filepath}")
        
        with open(path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        return self._parse_lines(lines)
    
    def parse_string(self, content: str) -> Dict[str, HalfEdgeMesh]:
        """
        Parseia conteúdo OBJ de uma string.
        
        Args:
            content: Conteúdo do arquivo OBJ como string
            
        Returns:
            Dict[str, HalfEdgeMesh]: Dicionário nome -> mesh
        """
        self.reset()
        lines = content.strip().split('\n')
        return self._parse_lines(lines)
    
    def _parse_lines(self, lines: List[str]) -> Dict[str, HalfEdgeMesh]:
        """Processa as linhas do arquivo OBJ."""
        
        # Inicializa objeto default
        self._objects[self._current_object] = {
            'vertices_indices': [],  # Índices dos vértices usados
            'faces': [],             # Lista de faces (índices de vértices)
            'lines': []              # Lista de linhas (pares de índices)
        }
        
        for i, line in enumerate(lines):
            self._line_number = i + 1
            self._parse_line(line.strip())
        
        # Converter para HalfEdgeMesh
        return self._build_meshes()
    
    def _parse_line(self, line: str):
        """Processa uma linha individual do arquivo OBJ."""
        
        # Ignorar linhas vazias e comentários
        if not line or line.startswith('#'):
            return
        
        parts = line.split()
        if not parts:
            return
        
        command = parts[0].lower()
        args = parts[1:]
        
        if command == 'o':
            # Novo objeto
            self._handle_object(args)
        elif command == 'v':
            # Vértice
            self._handle_vertex(args)
        elif command == 'f':
            # Face
            self._handle_face(args)
        elif command == 'l':
            # Linha
            self._handle_line(args)
        elif command == 'g':
            # Grupo (tratado como objeto)
            self._handle_object(args)
        # Ignorar outros comandos (vt, vn, mtllib, usemtl, etc.)
    
    def _handle_object(self, args: List[str]):
        """Processa diretiva de novo objeto (o nome)."""
        if args:
            name = ' '.join(args)
        else:
            name = f"object_{len(self._objects)}"
        
        self._current_object = name
        
        if name not in self._objects:
            self._objects[name] = {
                'vertices_indices': [],
                'faces': [],
                'lines': []
            }
    
    def _handle_vertex(self, args: List[str]):
        """Processa um vértice (v x y [z])."""
        if len(args) < 2:
            print(f"Aviso (linha {self._line_number}): vértice com menos de 2 coordenadas")
            return
        
        try:
            x = float(args[0])
            y = float(args[1])
            # z é ignorado para 2D (se presente)
            
            self._vertices.append((x, y))
        except ValueError as e:
            print(f"Erro (linha {self._line_number}): coordenadas inválidas - {e}")
    
    def _handle_face(self, args: List[str]):
        """Processa uma face (f v1 v2 v3 ...)."""
        if len(args) < 3:
            print(f"Aviso (linha {self._line_number}): face com menos de 3 vértices")
            return
        
        indices = []
        for arg in args:
            try:
                # Formato pode ser: v, v/vt, v/vt/vn, v//vn
                vertex_str = arg.split('/')[0]
                idx = int(vertex_str)
                
                # OBJ usa índices 1-based, converter para 0-based
                if idx > 0:
                    idx -= 1
                else:
                    # Índices negativos contam do final
                    idx = len(self._vertices) + idx
                
                if idx < 0 or idx >= len(self._vertices):
                    print(f"Aviso (linha {self._line_number}): índice de vértice inválido: {arg}")
                    return
                
                indices.append(idx)
                
            except ValueError:
                print(f"Erro (linha {self._line_number}): índice inválido: {arg}")
                return
        
        self._objects[self._current_object]['faces'].append(indices)
        
        # Registrar quais vértices são usados por este objeto
        for idx in indices:
            if idx not in self._objects[self._current_object]['vertices_indices']:
                self._objects[self._current_object]['vertices_indices'].append(idx)
    
    def _handle_line(self, args: List[str]):
        """Processa uma linha (l v1 v2 ...)."""
        if len(args) < 2:
            print(f"Aviso (linha {self._line_number}): linha com menos de 2 vértices")
            return
        
        indices = []
        for arg in args:
            try:
                idx = int(arg)
                if idx > 0:
                    idx -= 1
                else:
                    idx = len(self._vertices) + idx
                
                if idx < 0 or idx >= len(self._vertices):
                    print(f"Aviso (linha {self._line_number}): índice de vértice inválido: {arg}")
                    return
                
                indices.append(idx)
                
            except ValueError:
                print(f"Erro (linha {self._line_number}): índice inválido: {arg}")
                return
        
        # Adicionar segmentos de linha
        for i in range(len(indices) - 1):
            self._objects[self._current_object]['lines'].append((indices[i], indices[i+1]))
        
        for idx in indices:
            if idx not in self._objects[self._current_object]['vertices_indices']:
                self._objects[self._current_object]['vertices_indices'].append(idx)
    
    def _build_meshes(self) -> Dict[str, HalfEdgeMesh]:
        """Converte os dados parseados para estruturas HalfEdgeMesh."""
        meshes = {}
        
        for obj_name, obj_data in self._objects.items():
            # Pular objetos vazios
            if not obj_data['faces'] and not obj_data['lines']:
                continue
            
            mesh = HalfEdgeMesh(name=obj_name)
            
            # Mapear índices globais para locais
            global_to_local: Dict[int, int] = {}
            
            # Coletar todos os vértices usados
            all_indices = set(obj_data['vertices_indices'])
            for face in obj_data['faces']:
                all_indices.update(face)
            for line in obj_data['lines']:
                all_indices.update(line)
            
            # Adicionar vértices ao mesh
            for global_idx in sorted(all_indices):
                x, y = self._vertices[global_idx]
                mesh.add_vertex(x, y)
                global_to_local[global_idx] = len(global_to_local)
            
            # Adicionar faces
            for face_indices in obj_data['faces']:
                local_indices = [global_to_local[i] for i in face_indices]
                mesh.add_face(local_indices)
            
            # Adicionar linhas
            for v1, v2 in obj_data['lines']:
                local_v1 = global_to_local[v1]
                local_v2 = global_to_local[v2]
                mesh.add_line(local_v1, local_v2)
            
            meshes[obj_name] = mesh
        
        return meshes


class SceneManager:
    """
    Gerenciador de cena para múltiplos objetos.
    Mantém todos os objetos carregados e permite manipulação.
    """
    
    def __init__(self):
        self.objects: Dict[str, HalfEdgeMesh] = {}
        self._parser = OBJParser()
    
    def load_obj(self, filepath: str) -> List[str]:
        """
        Carrega objetos de um arquivo OBJ.
        
        Returns:
            Lista com nomes dos objetos carregados
        """
        meshes = self._parser.parse_file(filepath)
        
        loaded_names = []
        for name, mesh in meshes.items():
            # Se já existe objeto com mesmo nome, adicionar sufixo
            final_name = self._get_unique_name(name)
            mesh.name = final_name
            self.objects[final_name] = mesh
            loaded_names.append(final_name)
        
        return loaded_names
    
    def load_obj_string(self, content: str, base_name: str = "imported") -> List[str]:
        """Carrega objetos de uma string OBJ."""
        meshes = self._parser.parse_string(content)
        
        loaded_names = []
        for name, mesh in meshes.items():
            final_name = self._get_unique_name(name if name != "default" else base_name)
            mesh.name = final_name
            self.objects[final_name] = mesh
            loaded_names.append(final_name)
        
        return loaded_names
    
    def load_multiple_files(self, filepaths: List[str]) -> Dict[str, List[str]]:
        """
        Carrega múltiplos arquivos OBJ.
        
        Returns:
            Dict mapeando filepath -> lista de nomes carregados
        """
        result = {}
        for filepath in filepaths:
            try:
                names = self.load_obj(filepath)
                result[filepath] = names
            except Exception as e:
                print(f"Erro ao carregar {filepath}: {e}")
                result[filepath] = []
        return result
    
    def _get_unique_name(self, base_name: str) -> str:
        """Gera um nome único para o objeto."""
        if base_name not in self.objects:
            return base_name
        
        counter = 1
        while f"{base_name}_{counter}" in self.objects:
            counter += 1
        
        return f"{base_name}_{counter}"
    
    def add_object(self, mesh: HalfEdgeMesh, name: Optional[str] = None) -> str:
        """Adiciona um objeto à cena."""
        if name is None:
            name = mesh.name
        
        final_name = self._get_unique_name(name)
        mesh.name = final_name
        self.objects[final_name] = mesh
        
        return final_name
    
    def remove_object(self, name: str) -> bool:
        """Remove um objeto da cena."""
        if name in self.objects:
            del self.objects[name]
            return True
        return False
    
    def get_object(self, name: str) -> Optional[HalfEdgeMesh]:
        """Retorna um objeto pelo nome."""
        return self.objects.get(name)
    
    def get_all_objects(self) -> List[HalfEdgeMesh]:
        """Retorna todos os objetos."""
        return list(self.objects.values())
    
    def get_object_names(self) -> List[str]:
        """Retorna os nomes de todos os objetos."""
        return list(self.objects.keys())
    
    def clear(self):
        """Remove todos os objetos."""
        self.objects.clear()
    
    def get_scene_bounding_box(self) -> tuple[float, float, float, float]:
        """Retorna a bounding box de toda a cena."""
        if not self.objects:
            return (0, 0, 100, 100)
        
        xmin = float('inf')
        ymin = float('inf')
        xmax = float('-inf')
        ymax = float('-inf')
        
        for mesh in self.objects.values():
            bbox = mesh.get_bounding_box()
            xmin = min(xmin, bbox[0])
            ymin = min(ymin, bbox[1])
            xmax = max(xmax, bbox[2])
            ymax = max(ymax, bbox[3])
        
        return (xmin, ymin, xmax, ymax)
    
    def __len__(self):
        return len(self.objects)
    
    def __repr__(self):
        return f"SceneManager(objects={len(self.objects)})"


def export_obj(meshes: List[HalfEdgeMesh], filepath: str):
    """
    Exporta meshes para arquivo OBJ.
    
    Args:
        meshes: Lista de meshes para exportar
        filepath: Caminho do arquivo de saída
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write("# Exported by Sistema Gráfico 2D\n\n")
        
        vertex_offset = 0
        
        for mesh in meshes:
            f.write(f"o {mesh.name}\n")
            
            # Escrever vértices
            for v in mesh.vertices:
                f.write(f"v {v.x:.6f} {v.y:.6f} 0.0\n")
            
            # Escrever faces
            for face in mesh.faces:
                indices = [str(v.id + 1 + vertex_offset) for v in face.vertices()]
                f.write(f"f {' '.join(indices)}\n")
            
            # Escrever linhas (arestas sem face)
            edges_with_face = set()
            for face in mesh.faces:
                for he in face.half_edges():
                    edges_with_face.add((he.origin.id, he.destination().id))
                    edges_with_face.add((he.destination().id, he.origin.id))
            
            for he in mesh.half_edges:
                if he.face is None:
                    origin_id = he.origin.id
                    dest = he.destination()
                    if dest:
                        dest_id = dest.id
                        edge_key = (origin_id, dest_id)
                        if edge_key not in edges_with_face:
                            f.write(f"l {origin_id + 1 + vertex_offset} {dest_id + 1 + vertex_offset}\n")
                            edges_with_face.add(edge_key)
                            edges_with_face.add((dest_id, origin_id))
            
            f.write("\n")
            vertex_offset += len(mesh.vertices)


# =============================================================================
# Testes
# =============================================================================

if __name__ == "__main__":
    print("=== Teste do Parser OBJ ===\n")
    
    # Teste com string OBJ
    obj_content = """
    # Exemplo com múltiplos objetos
    
    o quadrado
    v 0 0
    v 10 0
    v 10 10
    v 0 10
    f 1 2 3 4
    
    o triangulo
    v 15 0
    v 25 0
    v 20 10
    f 5 6 7
    
    o linha_teste
    v 30 0
    v 40 10
    l 8 9
    """
    
    print("Parseando string OBJ...")
    parser = OBJParser()
    meshes = parser.parse_string(obj_content)
    
    print(f"\nObjetos encontrados: {len(meshes)}")
    for name, mesh in meshes.items():
        print(f"\n  {name}:")
        print(f"    {mesh}")
        print(f"    Vértices: {[(v.x, v.y) for v in mesh.vertices]}")
        print(f"    Arestas: {mesh.get_edge_coords()}")
        print(f"    BBox: {mesh.get_bounding_box()}")
    
    # Teste do SceneManager
    print("\n\n=== Teste do SceneManager ===\n")
    
    scene = SceneManager()
    names = scene.load_obj_string(obj_content)
    print(f"Objetos carregados: {names}")
    print(f"Total na cena: {len(scene)}")
    print(f"BBox da cena: {scene.get_scene_bounding_box()}")
    
    # Teste de exportação
    print("\n\nExportando para arquivo...")
    export_obj(scene.get_all_objects(), "/tmp/test_export.obj")
    print("Exportado para /tmp/test_export.obj")
    
    # Ler o arquivo exportado
    with open("/tmp/test_export.obj", 'r') as f:
        print("\nConteúdo exportado:")
        print(f.read())
    
    print("\n=== Testes concluídos ===")
